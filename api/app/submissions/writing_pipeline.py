"""Schreiben değerlendirme hattı (P04-T05, 04 §4).

    1. Ön kontrol   : boş mu, Almanca mı, kelime sayısı
    2. LanguageTool : hata listesi (ulaşılamazsa LLM ile devam edilir)
    3. LLM          : görev + (SCH-2'de) kaynak metin ve grafik verisi + rubrik + LT hataları + metin
    4. Doğrulama    : şema (gateway), alıntılar metinde aranır → konum; bulunamayan atılır
    5. Kurallar     : sert sınırlar (rubric.py) LLM puanının üstüne uygulanır
    6. Birleştirme  : LT ve LLM işaretlemeleri; çakışan aralıklarda LT önceliklidir
    7. Kayıt        : Feedback + ErrorAnnotation (commit'i kuyruk yapar)

Worker bu modülü `queue.HANDLERS["writing"]` üzerinden çağırır. Hata kodları:
`TEXT_EMPTY`, `TEXT_TOO_SHORT`, `NOT_GERMAN`, `TASK_NOT_FOUND`, `RUBRIC_MISSING`, `LLM_UNAVAILABLE`.
"""

from __future__ import annotations

import json
import logging
import re
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.ai import languagetool
from app.ai.llm_gateway import LLMResult, LLMUnavailableError
from app.ai.rubric import (
    CRITERIA,
    Rubric,
    RubricNotFoundError,
    apply_hard_rules,
    count_words,
    load_rubric,
)
from app.attempts.models import Attempt
from app.content.models import TaskRow
from app.content.schema import Task
from app.submissions.models import ErrorAnnotation, Feedback, Submission
from app.submissions.queue import JobError

log = logging.getLogger("app.submissions.writing")

PROMPT_PATH = Path(__file__).resolve().parent.parent / "ai" / "prompts" / "schreiben.md"
MIN_WORDS_TO_EVALUATE = 10
MAX_LT_ERRORS_IN_PROMPT = 25

IssueCategory = Literal[
    "grammatik", "rechtschreibung", "zeichensetzung", "wortschatz", "kohaerenz", "aufgabe"
]


# --------------------------------------------------------------------------- LLM çıktı şeması


class CriterionScore(BaseModel):
    score: int = Field(ge=0, le=5)
    comment: str


class Criteria(BaseModel):
    inhalt: CriterionScore
    aufgabenerfuellung: CriterionScore
    kohaerenz: CriterionScore
    wortschatz: CriterionScore
    grammatik: CriterionScore


class Issue(BaseModel):
    quote: str
    category: IssueCategory
    explanation: str
    suggestion: str | None = None


class WritingFeedbackLLM(BaseModel):
    score: int = Field(ge=0, le=5)
    summary: str
    criteria: Criteria
    strengths: list[str] = Field(default_factory=list)
    improvements: list[str] = Field(default_factory=list)
    issues: list[Issue] = Field(default_factory=list)
    source_errors: list[str] = Field(default_factory=list)
    redemittel: list[str] = Field(default_factory=list)
    improved_paragraph: str = ""


# --------------------------------------------------------------------------- 1. ön kontrol

_GERMAN_HINT_WORDS = """
der die das den dem des ein eine einen einem einer und oder aber nicht ist sind war
ich du er sie es wir ihr mit für auf zu von bei nach aus auch sich dass weil wenn als wie
noch nur sehr schon kann können haben hat habe werden wird man mein meine ihre im am
zum zur über unter durch gegen ohne um
"""
_GERMAN_HINTS = frozenset(_GERMAN_HINT_WORDS.split())
_TOKEN_RE = re.compile(r"[^\W\d_]+", re.UNICODE)
_CLOSING_RE = re.compile(r"\b(?:Gr(?:ü|ue)(?:ß|ss)(?:e|en)?|Gruß)\b[,!.]?", re.IGNORECASE)
MAX_SIGNATURE_WORDS = 6


def signature_start(text: str) -> int | None:
    """Grußformelden sonraki kısa imzanın başlangıcı; yoksa None.

    İmzadaki özel adlar (ör. „Eren") LanguageTool'a yazım hatası gibi görünür.
    """
    matches = list(_CLOSING_RE.finditer(text))
    if not matches:
        return None
    end = matches[-1].end()
    if len(_TOKEN_RE.findall(text[end:])) > MAX_SIGNATURE_WORDS:
        return None
    return end


def looks_german(text: str) -> bool:
    """Basit dil tespiti: sık Almanca sözcüklerin oranı veya umlaut/ß varlığı."""
    tokens = [t.lower() for t in _TOKEN_RE.findall(text)]
    if not tokens:
        return False
    ratio = sum(t in _GERMAN_HINTS for t in tokens) / len(tokens)
    has_umlaut = bool(re.search(r"[äöüÄÖÜß]", text))
    return ratio >= 0.12 or (has_umlaut and ratio >= 0.06)


def precheck(text: str) -> int:
    """Ön kontrol; kelime sayısını döner, değerlendirilemezse JobError fırlatır."""
    if not text or not text.strip():
        raise JobError("TEXT_EMPTY")
    words = count_words(text)
    if words < MIN_WORDS_TO_EVALUATE:
        raise JobError("TEXT_TOO_SHORT")
    if not looks_german(text):
        raise JobError("NOT_GERMAN")
    return words


# --------------------------------------------------------------------------- 4. alıntı → konum


def locate_quote(text: str, quote: str) -> tuple[int, int] | None:
    """Alıntıyı metinde arar: birebir, sonra büyük/küçük harf ve boşluk farkı gözetmeden."""
    quote = quote.strip().strip("\"'„“”»«")
    if not quote:
        return None
    pos = text.find(quote)
    if pos != -1:
        return pos, pos + len(quote)
    words = [re.escape(w) for w in quote.split()]
    if not words:
        return None
    m = re.search(r"\s+".join(words), text, flags=re.IGNORECASE)
    return (m.start(), m.end()) if m else None


# --------------------------------------------------------------------------- 6. birleştirme


@dataclass(frozen=True)
class Annotation:
    start: int
    end: int
    category: str
    source: str  # languagetool | llm
    original: str
    suggestion: str | None
    explanation: str | None


def merge_annotations(lt: list[Annotation], llm: list[Annotation]) -> list[Annotation]:
    """LT işaretlemeleri her zaman kalır; LT ile çakışan LLM işaretlemesi atılır."""
    merged = list(lt)
    for a in llm:
        overlaps = any(a.start < b.end and b.start < a.end for b in merged)
        if not overlaps:
            merged.append(a)
    return sorted(merged, key=lambda a: (a.start, a.end))


# --------------------------------------------------------------------------- 3. LLM istemi


def _load_prompt() -> str:
    return PROMPT_PATH.read_text(encoding="utf-8")


def _task_context(task: Task) -> str:
    parts = [f"Aufgabentyp: {task.task_type} · Niveau: {task.level}", f"Titel: {task.title}"]
    if task.instructions:
        parts.append(f"Aufgabenstellung:\n{task.instructions.strip()}")
    for item in task.items:
        if item.type == "open_text" and getattr(item, "prompt", None):
            parts.append(f"Hinweis im Eingabefeld: {item.prompt}")
    for s in task.stimulus or []:
        title = f" – {s.title}" if s.title else ""
        if s.body:
            parts.append(f"Quelle ({s.kind}{title}):\n{s.body.strip()}")
        if s.data is not None:
            parts.append(
                f"Quelle ({s.kind}{title}), Daten der Grafik:\n"
                + json.dumps(s.data, ensure_ascii=False)
            )
        if s.alt and not s.body:
            parts.append(f"Beschreibung der Grafik: {s.alt}")
    return "\n\n".join(parts)


def build_messages(
    task: Task, rubric: Rubric, text: str, words: int, lt_issues: list[Annotation]
) -> list[dict[str, str]]:
    system = _load_prompt().replace("{RUBRIK}", rubric.render())
    if lt_issues:
        lt_lines = "\n".join(
            f"- „{a.original}“ ({a.category}): {a.explanation or ''}"
            for a in lt_issues[:MAX_LT_ERRORS_IN_PROMPT]
        )
    else:
        lt_lines = "- (keine)"
    user = (
        f"{_task_context(task)}\n\n"
        f"Bereits gefundene Fehler (LanguageTool):\n{lt_lines}\n\n"
        f"Text der lernenden Person ({words} Wörter):\n<<<\n{text}\n>>>"
    )
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


# --------------------------------------------------------------------------- hat


LLMCall = Callable[[list[dict[str, str]], type[BaseModel], str], LLMResult]
LTCall = Callable[[str], list[languagetool.LTIssue]]


def _default_llm(messages, schema, task_kind):
    from app.ai.llm_gateway import complete_json

    return complete_json(messages, schema, task_kind)


def _load_task(db: Session, sub: Submission) -> Task:
    attempt = db.get(Attempt, sub.attempt_id)
    row = db.get(TaskRow, attempt.task_id) if attempt else None
    if row is None:
        raise JobError("TASK_NOT_FOUND")
    return Task.model_validate(row.content)


def _open_text_limits(task: Task) -> tuple[int | None, int | None]:
    for item in task.items:
        if item.type == "open_text":
            return getattr(item, "min_words", None), getattr(item, "max_words", None)
    return None, None


def evaluate_writing(
    task: Task,
    text: str,
    *,
    llm: LLMCall | None = None,
    lt: LTCall | None = None,
) -> Feedback:
    """Metni değerlendirir ve kaydedilmemiş bir Feedback döner."""
    llm = llm or _default_llm
    lt = lt or languagetool.check_text
    words = precheck(text)

    rubric_id = (task.scoring.rubric_id if task.scoring else None) or task.task_type
    try:
        rubric = load_rubric(rubric_id)
    except RubricNotFoundError:
        raise JobError("RUBRIC_MISSING") from None

    # 2. LanguageTool
    lt_annotations: list[Annotation] = []
    lt_status = "ok"
    sig = signature_start(text)
    try:
        for i in lt(text):
            if sig is not None and i.start >= sig and i.category == "rechtschreibung":
                continue
            lt_annotations.append(
                Annotation(
                    i.start, i.end, i.category, "languagetool", i.original, i.suggestion, i.message
                )
            )
    except languagetool.LanguageToolError:
        lt_status = "unavailable"
        log.warning("LanguageTool nicht erreichbar – Bewertung nur mit LLM.")

    # 3. LLM
    messages = build_messages(task, rubric, text, words, lt_annotations)
    try:
        result = llm(messages, WritingFeedbackLLM, f"schreiben:{rubric.id}")
    except LLMUnavailableError:
        raise JobError("LLM_UNAVAILABLE") from None
    out = WritingFeedbackLLM.model_validate(result.data)

    # 4. Alıntı doğrulama
    llm_annotations: list[Annotation] = []
    dropped = 0
    for issue in out.issues:
        span = locate_quote(text, issue.quote)
        if span is None:
            dropped += 1
            continue
        start, end = span
        llm_annotations.append(
            Annotation(
                start,
                end,
                issue.category,
                "llm",
                text[start:end],
                issue.suggestion,
                issue.explanation,
            )
        )

    # 5. Sert kurallar
    min_words, max_words = _open_text_limits(task)
    criteria = {k: getattr(out.criteria, k).model_dump() for k in CRITERIA}
    score, criteria, applied = apply_hard_rules(
        rubric.id,
        score=out.score,
        criteria=criteria,
        words=words,
        min_words=min_words,
        max_words=max_words,
        source_errors=out.source_errors,
    )

    # 6. Birleştirme
    annotations = merge_annotations(lt_annotations, llm_annotations)

    # 7. Kayıt (commit'i kuyruk yapar)
    fb = Feedback(
        score=score,
        criteria={
            **criteria,
            "strengths": out.strengths,
            "improvements": out.improvements,
            "redemittel": out.redemittel,
            "source_errors": out.source_errors,
            "meta": {
                "rubric_id": rubric.id,
                "llm_score": out.score,
                "applied_rules": applied,
                "word_count": words,
                "languagetool": lt_status,
                "dropped_quotes": dropped,
            },
        },
        summary=out.summary,
        improved_version=out.improved_paragraph or None,
        provider=result.provider,
        model=result.model,
        latency_ms=result.latency_ms,
        from_cache=result.cached,
    )
    for a in annotations:
        fb.annotations.append(
            ErrorAnnotation(
                start=a.start,
                end=a.end,
                category=a.category,
                source=a.source,
                original=a.original,
                suggestion=a.suggestion,
                explanation=a.explanation,
            )
        )
    return fb


def handle_writing(db: Session, sub: Submission) -> Feedback:
    """Worker işleyicisi (`queue.HANDLERS["writing"]`)."""
    return evaluate_writing(_load_task(db, sub), sub.text or "")
