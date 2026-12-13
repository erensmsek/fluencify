"""Konuşma rubrikleri ve sert kurallar (P05-T05, 04 §5).

Yazma rubriklerinden (`rubric.py`, P04-T05) ayrı tutulur: kriterler farklıdır ve SPR-1 gibi
puanlanmayan görevler vardır. Dosyalar: `content/rubrics/sprechen/SPR-*.yaml`, `GEN-SPEAK.yaml`
(`skill: sprechen`).

Sert kurallar (LLM puanının üstüne uygulanır):

- Verilen konuşma süresinin %30'undan azı kullanıldıysa → toplam en fazla 2 (`SHORT_ANSWER`).
- Konu dışı (LLM `inhalt` ≤ 1) → toplam en fazla 1 (`OFF_TOPIC`).
- Kaynaklı görevler (SPR-3): kaynakta olmayan veya kaynakla çelişen bilgi (`source_errors`)
  varsa `aufgabenerfuellung` 1 puan düşer (`SOURCE_ERRORS`).
- Akıcılık ölçüleri bandı "niedrig" ise `fluessigkeit` en fazla 2 (`FLUENCY_BAND`); LLM
  transkriptte duraklamaları göremez, bu yüzden ölçü öncelikli kanıttır.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml
from pydantic import BaseModel, Field

from app.core.config import get_settings

SPEAKING_CRITERIA = (
    "inhalt",
    "aufgabenerfuellung",
    "situationsangemessenheit",
    "kohaerenz",
    "sprachliche_mittel",
    "korrektheit",
    "fluessigkeit",
)
SHORT_ANSWER_RATIO = 0.3


class Criterion(BaseModel):
    name: str
    indicators: list[str] = Field(default_factory=list)


class RubricExample(BaseModel):
    transcript: str
    note: str | None = None
    score: int | None = Field(default=None, ge=0, le=5)
    rationale: str


class SpeakingRubric(BaseModel):
    id: str
    skill: str = "sprechen"
    title: str
    task_summary: str
    # SPR-1 (ısınma) puanlanmaz: yalnızca kısa geri bildirim (P05-T05)
    scored: bool = True
    # Kaynak metne dayalı mı (SPR-3): kaynağa sadakat kontrol edilir
    source_based: bool = False
    bands: dict[int, str]
    criteria: dict[str, Criterion]
    examples: list[RubricExample] = Field(default_factory=list)

    def check(self) -> None:
        if self.skill != "sprechen":
            raise ValueError(f"{self.id}: skill 'sprechen' olmalı")
        if sorted(self.bands) != [0, 1, 2, 3, 4, 5]:
            raise ValueError(f"{self.id}: bands 0–5 eksiksiz olmalı")
        if tuple(self.criteria) != SPEAKING_CRITERIA:
            raise ValueError(f"{self.id}: kriterler sırasıyla {SPEAKING_CRITERIA} olmalı")
        for ex in self.examples:
            if self.scored and ex.score is None:
                raise ValueError(f"{self.id}: puanlanan rubrikte örneklerin puanı olmalı")

    def render(self) -> str:
        """LLM sistem istemine eklenen düz metin."""
        lines = [f"### {self.id} – {self.title}", self.task_summary.strip(), ""]
        if not self.scored:
            lines += ["Diese Aufgabe wird NICHT benotet (Aufwärmaufgabe). Gib trotzdem Noten als Orientierung an; sie werden nicht angezeigt.", ""]  # fmt: skip
        lines.append("Bänder (0–5):")
        lines += [f"- {k}: {v}" for k, v in sorted(self.bands.items(), reverse=True)]
        lines += ["", "Kriterien:"]
        for key, c in self.criteria.items():
            lines.append(f"- `{key}` ({c.name}): " + "; ".join(c.indicators))
        if self.examples:
            lines += ["", "Beispiele (Transkripte):"]
            for ex in self.examples:
                note = f" ({ex.note})" if ex.note else ""
                grade = f" → Note {ex.score}." if ex.score is not None else " →"
                lines.append(f'- Transkript{note}: "{ex.transcript.strip()}"{grade} {ex.rationale}')
        return "\n".join(lines)


class RubricNotFoundError(Exception):
    pass


def rubrics_dir() -> Path:
    # Alt klasör: yazma rubrikleriyle (rubrics/*.yaml, P04-T05) karışmasın.
    return Path(get_settings().content_dir) / "rubrics" / "sprechen"


@lru_cache(maxsize=32)
def _load(path: str, mtime: float) -> SpeakingRubric:
    with open(path, encoding="utf-8") as f:
        rubric = SpeakingRubric.model_validate(yaml.safe_load(f))
    rubric.check()
    return rubric


def load_speaking_rubric(rubric_id: str, directory: Path | None = None) -> SpeakingRubric:
    path = (directory or rubrics_dir()) / f"{rubric_id}.yaml"
    if not path.is_file():
        raise RubricNotFoundError(rubric_id)
    return _load(str(path), path.stat().st_mtime)


def apply_speaking_rules(
    *,
    score: int,
    criteria: dict[str, dict],
    speaking_time_ratio: float,
    fluency_band: str | None,
    source_errors: list[str] | None = None,
) -> tuple[int, dict[str, dict], list[str]]:
    """(yeni puan, yeni kriterler, uygulanan kurallar)."""
    criteria = {k: dict(v) for k, v in criteria.items()}
    applied: list[str] = []

    if source_errors and "aufgabenerfuellung" in criteria:
        old = int(criteria["aufgabenerfuellung"].get("score", 0))
        criteria["aufgabenerfuellung"]["score"] = max(0, old - 1)
        applied.append("SOURCE_ERRORS")

    fluency = criteria.get("fluessigkeit")
    if fluency_band == "niedrig" and fluency and int(fluency.get("score", 0)) > 2:
        fluency["score"] = 2
        applied.append("FLUENCY_BAND")

    if speaking_time_ratio < SHORT_ANSWER_RATIO and score > 2:
        score = 2
        applied.append("SHORT_ANSWER")

    inhalt = criteria.get("inhalt", {}).get("score")
    if inhalt is not None and int(inhalt) <= 1 and score > 1:
        score = 1
        applied.append("OFF_TOPIC")

    return max(0, min(5, score)), criteria, applied
