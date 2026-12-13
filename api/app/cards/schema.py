"""Deste YAML şeması (content/decks/*.yaml), P11-T01.

Örnek:

    id: a1-wohnen
    title: Wohnen
    level: A1
    topics: [wohnen]
    meta: {author: Mert Mirzaoğlu, review_status: format_reviewed, source: ...}
    sections:
      - title: Räume und Gebäude
        tip_tr: "-zimmer ile biten kelimeler das'dır."
        cards:
          - {n: 1, word: Wohnung, article: die, plural: die Wohnungen, pos: Nomen,
             definition: "...", example: "...", translation_tr: "daire, ev"}
"""

from __future__ import annotations

import re

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.content.schema import Level, ReviewStatus

ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,62}$")
ARTICLES = {"der", "die", "das"}


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class CardSpec(_Strict):
    n: int = Field(ge=1, le=999)
    word: str = Field(min_length=1, max_length=120)
    article: str | None = None
    plural: str | None = None
    pos: str = Field(min_length=2, max_length=32)
    definition: str = Field(min_length=3)
    example: str | None = None
    translation_tr: str | None = None

    @field_validator("article", "plural", mode="before")
    @classmethod
    def _dash_is_none(cls, v):
        if isinstance(v, str) and v.strip() in {"", "-", "–", "—"}:
            return None
        return v

    @model_validator(mode="after")
    def _noun_has_article(self):
        if self.article is not None and self.article not in ARTICLES:
            raise ValueError(f"article '{self.article}' muss der/die/das sein")
        if self.pos.lower().startswith("nomen") and self.article is None:
            raise ValueError(f"Nomen '{self.word}' braucht einen Artikel")
        return self


class SectionSpec(_Strict):
    title: str = Field(min_length=1)
    tip_tr: str | None = None
    cards: list[CardSpec] = Field(min_length=1)


class DeckMeta(_Strict):
    author: str
    review_status: ReviewStatus = ReviewStatus.DRAFT
    source: str | None = None
    created: str | None = None


class DeckSpec(_Strict):
    id: str
    title: str = Field(min_length=1)
    description: str | None = None
    level: Level
    level_to: Level | None = None
    topics: list[str] = Field(default_factory=list)
    position: int = 0
    meta: DeckMeta
    sections: list[SectionSpec] = Field(min_length=1)

    @field_validator("id")
    @classmethod
    def _id_format(cls, v: str) -> str:
        if not ID_RE.match(v):
            raise ValueError("id: nur a–z, 0–9 und '-', 2–63 Zeichen")
        return v

    @model_validator(mode="after")
    def _unique_numbers(self):
        nums = [c.n for s in self.sections for c in s.cards]
        dupes = sorted({n for n in nums if nums.count(n) > 1})
        if dupes:
            raise ValueError(f"doppelte Kartennummern: {dupes}")
        return self

    def card_id(self, card: CardSpec) -> str:
        return f"{self.id}-{card.n:03d}"

    @property
    def card_count(self) -> int:
        return sum(len(s.cards) for s in self.sections)
