from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class DeckStats(BaseModel):
    total: int
    new: int
    due: int
    learned: int


class DeckOut(BaseModel):
    id: str
    title: str
    description: str | None
    level: str
    level_to: str | None
    topics: list[str]
    stats: DeckStats


class SectionOut(BaseModel):
    title: str
    tip_tr: str | None


class CardOut(BaseModel):
    id: str
    position: int
    section: int
    word: str
    article: str | None
    plural: str | None
    pos: str
    definition: str
    example: str | None
    translation_tr: str | None
    # Kullanıcının durumu (hiç tekrar edilmediyse box=None)
    box: int | None = None
    due_at: datetime | None = None


class DeckDetail(DeckOut):
    sections: list[SectionOut]
    cards: list[CardOut]


class ReviewIn(BaseModel):
    result: Literal["gewusst", "nochmal"]


class ReviewOut(BaseModel):
    card_id: str
    box: int
    due_at: datetime
    learned: bool
    deck_stats: DeckStats


class SummaryOut(BaseModel):
    """Heute ve panel için: kaç kart sırada, bugün kaç tekrar, seri."""

    due_total: int
    new_total: int
    learned_total: int
    reviewed_today: int
    streak_days: int
    # Önerilen deste: önce vadesi gelen kartı en çok olan, yoksa başlanmış ama bitmemiş, yoksa ilk deste
    suggested_deck: DeckOut | None
