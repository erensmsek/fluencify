"""Sprechen değerlendirme hattı (P05-T05, 04 §5 adım 6–7).

    1. Girdi       : görev (+ SPR-3 kaynak metni), transkript, akıcılık metrikleri (T04)
    2. LanguageTool: transkriptte yalnızca dilbilgisi; yazım, büyük harf ve noktalama atılır
                     (STT bunları kendisi koyar, öğrencinin hatası değil). Ulaşılamazsa atlanır.
    3. LLM         : rubrik + transkript + metrikler → JSON (`SpeakingFeedbackLLM`)
    4. Doğrulama   : alıntılar transkriptte aranır; bulunamayan atılır; telaffuzdan söz eden
                     güçlü yön/öneri maddeleri atılır (telaffuz ölçülmez)
    5. Kurallar    : `speaking_rubric.apply_speaking_rules` (kısa cevap, konu dışı, kaynak, akıcılık)
    6. Kayıt       : Feedback + ErrorAnnotation (commit'i kuyruk yapar)

Puanlanmayan rubrikte (SPR-1) `Feedback.score` boş kalır ve kriter notları saklanmaz; yalnızca
yorumlar, öneriler ve Redemittel gösterilir.

Hata kodları: `RUBRIC_MISSING`, `LLM_UNAVAILABLE`.
"""

from __future__ import annotations

import json
import logging
import re
from collections.abc import Callable
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from app.ai import languagetool
from app.ai.llm_gateway import LLMResult, LLMUnavailableError
from app.ai.speaking_rubric import (
    SPEAKING_CRITERIA,
    RubricNotFoundError,
    SpeakingRubric,
    apply_speaking_rules,
    load_speaking_rubric,
)
from app.content.schema import Task
from app.submissions.models import ErrorAnnotation, Feedback, SpeechMetricsRow, Submission
from app.submissions.queue import JobError
from app.submissions.writing_pipeline import Annotation, locate_quote, merge_annotations

log = logging.getLogger("app.submissions.speaking_pipeline")

PROMPT_PATH = Path(__file__).resolve().parent.parent / "ai" / "prompts" / "sprechen.md"
# Konuşmada yalnızca bunlar anlamlı (yazım/noktalama STT'nin işi)
LT_KEEP_CATEGORIES = frozenset({"grammatik"})
# STT büyük harfi kendisi seçer: CASING kökenli "grammatik" kuralları da atılır
LT_DROP_RULE_PREFIXES = ("UPPERCASE", "LOWERCASE", "DE_CASE", "CASING")
MAX_LT_IN_PROMPT = 15

# Telaffuz ölçülemez (04 §5): LLM yine de söz ederse o madde atılır.
_PRONUNCIATION_RE = re.compile(r"aussprache|ausgesprochen|aussprechen|betonung|akzent", re.I)

IssueCategory = Literal["grammatik", "wortschatz", "register", "kohaerenz", "aufgabe"]


class CriterionScore(BaseModel):
    score: int = Field(ge=0, le=5)
    comment: str


class SpeakingCriteria(BaseModel):
    inhalt: CriterionScore
    aufgabenerfuellung: CriterionScore
    situationsangemessenheit: CriterionScore
    kohaerenz: CriterionScore
    sprachliche_mittel: CriterionScore
    korrektheit: CriterionScore
    fluessigkeit: CriterionScore


class SpeakingIssue(BaseModel):
    quote: str
    category: IssueCategory
    explanation: str
    suggestion: str | None = None


class BetterPhrasing(BaseModel):
    original: str
    improved: str


class SpeakingFeedbackLLM(BaseModel):
    score: int = Field(ge=0, le=5)
    summary: str
    criteria: SpeakingCriteria
    strengths: list[str] = Field(default_factory=list)
    improvements: list[str] = Field(default_factory=list)
    issues: list[SpeakingIssue] = Field(default_factory=list)
    source_errors: list[str] = Field(default_factory=list)
    redemittel: list[str] = Field(default_factory=list)
    better_phrasings: list[BetterPhrasing] = Field(default_factory=list)


LLMCall = Callable[[list[dict[str, str]], type[BaseModel], str], LLMResult]
LTCall = Callable[[str], list[languagetool.LTIssue]]


def _default_llm(messages, schema, task_kind):
    from app.ai.llm_gateway import complete_json

    return complete_json(messages, schema, task_kind)


def _task_context(task: Task, rubric: SpeakingRubric) -> str:
    parts = [f"Aufgabentyp: {task.task_type} · Niveau: {task.level}", f"Titel: {task.title}"]
    if task.instructions:
        parts.append(f"Aufgabenstellung:\n{task.instructions.strip()}")
    for item in task.items:
        if item.type == "speech" and getattr(item, "prompt", None):
            parts.append(f"Hinweis: {item.prompt}")
    for s in task.stimulus or []:
        title = f" – {s.title}" if s.title else ""
        label = "Lesetext (Quelle)" if rubric.source_based and s.kind == "text" else s.kind
        if s.body:
            parts.append(f"{label}{title}:\n{s.body.strip()}")
        if s.data is not None:
            parts.append(f"{label}{title}, Daten:\n" + json.dumps(s.data, ensure_ascii=False))
        if s.transcript:
            parts.append(f"Gesprochener Input ({s.kind}{title}):\n{s.transcript.strip()}")
    if task.timing.answer_seconds:
        parts.append(f"Vorgesehene Sprechzeit: {task.timing.answer_seconds} Sekunden")
    return "\n\n".join(parts)


def _metrics_text(m: SpeechMetricsRow) -> str:
    conf = (
        f", mittlere Erkennungssicherheit {m.mean_word_confidence:.2f}"
        if m.mean_word_confidence is not None
        else ""
    )
    return (
        f"- Sprechzeit: {m.speaking_seconds:.0f} s ({m.speaking_time_ratio:.0%} der vorgesehenen Zeit)\n"
        f"- Wörter pro Minute (ohne Füllwörter): {m.words_per_minute:.0f}\n"
        f"- Pausen über 0,5 s: {m.pause_count}, davon über 1,5 s: {m.long_pause_count}\n"
        f"- Füllwörter: {m.filler_count}{conf}\n"
        f"- Automatisches Flüssigkeitsband: {m.fluency_band}"
    )


def build_messages(
    task: Task,
    rubric: SpeakingRubric,
    transcript: str,
    metrics: SpeechMetricsRow,
    lt_issues: list[Annotation],
) -> list[dict[str, str]]:
    system = PROMPT_PATH.read_text(encoding="utf-8").replace("{RUBRIK}", rubric.render())
    lt_lines = (
        "\n".join(f"- „{a.original}“: {a.explanation or ''}" for a in lt_issues[:MAX_LT_IN_PROMPT])
        or "- (keine)"
    )
    user = (
        f"{_task_context(task, rubric)}\n\n"
        f"Messwerte zur Flüssigkeit:\n{_metrics_text(metrics)}\n\n"
        f"Automatisch gefundene Grammatikhinweise (LanguageTool, nicht wiederholen):\n{lt_lines}\n\n"
        f"Transkript der Antwort:\n<<<\n{transcript}\n>>>"
    )
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def without_pronunciation(items: list[str]) -> list[str]:
    return [i for i in items if not _PRONUNCIATION_RE.search(i)]


def transcript_lt(transcript: str, lt: LTCall) -> tuple[list[Annotation], str]:
    """LanguageTool yalnızca dilbilgisi için; (işaretler, durum)."""
    try:
        issues = lt(transcript)
    except languagetool.LanguageToolError:
        log.warning("LanguageTool nicht erreichbar – Sprechbewertung nur mit LLM.")
        return [], "unavailable"
    out = [
        Annotation(i.start, i.end, i.category, "languagetool", i.original, i.suggestion, i.message)
        for i in issues
        if i.category in LT_KEEP_CATEGORIES and not i.rule_id.startswith(LT_DROP_RULE_PREFIXES)
    ]
    return out, "ok"


def evaluate_speaking(
    task: Task,
    transcript: str,
    metrics: SpeechMetricsRow,
    *,
    llm: LLMCall | None = None,
    lt: LTCall | None = None,
) -> Feedback:
    """Transkripti değerlendirir ve kaydedilmemiş bir Feedback döner."""
    llm = llm or _default_llm
    lt = lt or languagetool.check_text
    rubric_id = (task.scoring.rubric_id if task.scoring else None) or task.task_type
    try:
        rubric = load_speaking_rubric(rubric_id)
    except RubricNotFoundError:
        raise JobError("RUBRIC_MISSING") from None

    lt_annotations, lt_status = transcript_lt(transcript, lt)
    messages = build_messages(task, rubric, transcript, metrics, lt_annotations)
    try:
        result = llm(messages, SpeakingFeedbackLLM, f"sprechen:{rubric.id}")
    except LLMUnavailableError:
        raise JobError("LLM_UNAVAILABLE") from None
    out = SpeakingFeedbackLLM.model_validate(result.data)

    llm_annotations: list[Annotation] = []
    dropped = 0
    for issue in out.issues:
        span = locate_quote(transcript, issue.quote)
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
                transcript[start:end],
                issue.suggestion,
                issue.explanation,
            )
        )
    phrasings = [
        p.model_dump() for p in out.better_phrasings if locate_quote(transcript, p.original)
    ]

    criteria = {k: getattr(out.criteria, k).model_dump() for k in SPEAKING_CRITERIA}
    score, criteria, applied = apply_speaking_rules(
        score=out.score,
        criteria=criteria,
        speaking_time_ratio=metrics.speaking_time_ratio,
        fluency_band=metrics.fluency_band,
        source_errors=out.source_errors if rubric.source_based else None,
    )
    if not rubric.scored:
        # SPR-1: puan gösterilmez; yalnızca yorumlar kalır
        criteria = {k: {"comment": v["comment"]} for k, v in criteria.items()}

    fb = Feedback(
        score=score if rubric.scored else None,
        criteria={
            **criteria,
            "strengths": without_pronunciation(out.strengths),
            "improvements": without_pronunciation(out.improvements),
            "redemittel": out.redemittel,
            "better_phrasings": phrasings,
            "source_errors": out.source_errors if rubric.source_based else [],
            "meta": {
                "rubric_id": rubric.id,
                "scored": rubric.scored,
                "llm_score": out.score,
                "applied_rules": applied,
                "languagetool": lt_status,
                "dropped_quotes": dropped,
                "fluency_band": metrics.fluency_band,
            },
        },
        summary=out.summary,
        improved_version=None,
        provider=result.provider,
        model=result.model,
        latency_ms=result.latency_ms,
        from_cache=result.cached,
    )
    for a in merge_annotations(lt_annotations, llm_annotations):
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


def handle_analysis(task: Task, sub: Submission) -> Feedback:
    """`speaking.analyze_speaking` buradan çağırır."""
    if sub.speech_metrics is None:
        raise JobError("METRICS_MISSING")
    return evaluate_speaking(task, sub.transcript or "", sub.speech_metrics)
