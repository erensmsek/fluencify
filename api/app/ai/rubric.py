"""Yazma rubrikleri ve sert kurallar (P04-T05, 04 §4).

Rubrikler `content/rubrics/<id>.yaml` dosyalarındadır. Sert kurallar LLM puanından bağımsızdır
ve LLM puanının üstüne uygulanır:

- SCH-1: < 120 kelime → en fazla 2; 120–199 kelime → en fazla 3.
- SCH-2: > 200 veya < 70 kelime → en fazla 3.
- Diğer rubrikler (ör. GEN-WRITE): görevin `min_words` değerinin yarısından azsa → en fazla 2,
  `min_words` altındaysa veya `max_words` değerinin 1,5 katını aşıyorsa → en fazla 3.
- Konu dışı (LLM `inhalt` ≤ 1) → toplam en fazla 1.
- Kaynaklı görevler (SCH-2): kaynakta olmayan veya grafikle çelişen bilgi (`source_errors`)
  varsa `aufgabenerfuellung` 1 puan düşer.
"""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import yaml
from pydantic import BaseModel, Field

from app.core.config import get_settings

CRITERIA = ("inhalt", "aufgabenerfuellung", "kohaerenz", "wortschatz", "grammatik")

_WORD_RE = re.compile(r"[^\W\d_]+(?:[-'’][^\W\d_]+)*|\d+(?:[.,]\d+)*", re.UNICODE)


def count_words(text: str) -> int:
    """Kelime sayısı: harf dizileri (tireli birleşikler tek kelime) ve sayılar."""
    return len(_WORD_RE.findall(text))


class WordLimits(BaseModel):
    min: int | None = None
    max: int | None = None


class Criterion(BaseModel):
    name: str
    indicators: list[str] = Field(default_factory=list)


class RubricExample(BaseModel):
    text: str
    note: str | None = None
    score: int = Field(ge=0, le=5)
    rationale: str


class Rubric(BaseModel):
    id: str
    title: str
    task_summary: str
    word_limits: WordLimits = Field(default_factory=WordLimits)
    bands: dict[int, str]
    criteria: dict[str, Criterion]
    examples: list[RubricExample] = Field(default_factory=list)

    def check(self) -> None:
        if sorted(self.bands) != [0, 1, 2, 3, 4, 5]:
            raise ValueError(f"{self.id}: bands 0–5 eksiksiz olmalı")
        if tuple(self.criteria) != CRITERIA:
            raise ValueError(f"{self.id}: kriterler sırasıyla {CRITERIA} olmalı")

    def render(self) -> str:
        """LLM sistem istemine eklenen düz metin."""
        lines = [f"### {self.id} – {self.title}", self.task_summary.strip(), "", "Bänder (0–5):"]
        lines += [f"- {k}: {v}" for k, v in sorted(self.bands.items(), reverse=True)]
        lines += ["", "Kriterien:"]
        for key, c in self.criteria.items():
            lines.append(f"- `{key}` ({c.name}): " + "; ".join(c.indicators))
        if self.examples:
            lines += ["", "Beispiele:"]
            for ex in self.examples:
                note = f" ({ex.note})" if ex.note else ""
                lines.append(f'- Text{note}: "{ex.text.strip()}" → Note {ex.score}. {ex.rationale}')
        return "\n".join(lines)


class RubricNotFoundError(Exception):
    pass


def rubrics_dir() -> Path:
    return Path(get_settings().content_dir) / "rubrics"


@lru_cache(maxsize=32)
def _load(path: str, mtime: float) -> Rubric:
    with open(path, encoding="utf-8") as f:
        rubric = Rubric.model_validate(yaml.safe_load(f))
    rubric.check()
    return rubric


def load_rubric(rubric_id: str, directory: Path | None = None) -> Rubric:
    path = (directory or rubrics_dir()) / f"{rubric_id}.yaml"
    if not path.is_file():
        raise RubricNotFoundError(rubric_id)
    return _load(str(path), path.stat().st_mtime)


# --------------------------------------------------------------------------- sert kurallar


def _length_cap(
    rubric_id: str, words: int, min_words: int | None, max_words: int | None
) -> tuple[int | None, str | None]:
    if rubric_id == "SCH-1":
        if words < 120:
            return 2, "SCH1_UNDER_120"
        if words < 200:
            return 3, "SCH1_UNDER_200"
        return None, None
    if rubric_id == "SCH-2":
        if words < 70:
            return 3, "SCH2_UNDER_70"
        if words > 200:
            return 3, "SCH2_OVER_200"
        return None, None
    if min_words and words < min_words / 2:
        return 2, "UNDER_HALF_MIN"
    if min_words and words < min_words:
        return 3, "UNDER_MIN"
    if max_words and words > max_words * 1.5:
        return 3, "OVER_MAX"
    return None, None


def apply_hard_rules(
    rubric_id: str,
    *,
    score: int,
    criteria: dict[str, dict],
    words: int,
    min_words: int | None = None,
    max_words: int | None = None,
    source_errors: list[str] | None = None,
) -> tuple[int, dict[str, dict], list[str]]:
    """LLM puanına sert kuralları uygular. (yeni puan, yeni kriterler, uygulanan kurallar) döner."""
    criteria = {k: dict(v) for k, v in criteria.items()}
    applied: list[str] = []

    if source_errors and "aufgabenerfuellung" in criteria:
        old = int(criteria["aufgabenerfuellung"].get("score", 0))
        criteria["aufgabenerfuellung"]["score"] = max(0, old - 1)
        applied.append("SOURCE_ERRORS")

    cap, rule = _length_cap(rubric_id, words, min_words, max_words)
    if cap is not None and score > cap:
        score = cap
        applied.append(rule)

    inhalt = criteria.get("inhalt", {}).get("score")
    if inhalt is not None and int(inhalt) <= 1 and score > 1:
        score = 1
        applied.append("OFF_TOPIC")

    return max(0, min(5, score)), criteria, applied
