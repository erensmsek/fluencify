"""Madde bankası: content/einstufung/items.yaml (P18-T02).

Bank veritabanına seed edilmez; dosyadan okunur ve süreç boyunca önbellekte tutulur.
Doğru cevaplar yalnızca sunucuda kalır (`public_item` cevabı çıkarır).
"""

from __future__ import annotations

from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.core.config import get_settings

LEVELS: tuple[str, ...] = ("A1", "A2", "B1", "B2", "C1")
LevelStr = Literal["A1", "A2", "B1", "B2", "C1"]
Id = str


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Option(_Model):
    id: Id = Field(min_length=1, max_length=16)
    text: str = Field(min_length=1)


class PlacementItem(_Model):
    id: Id = Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")
    level: LevelStr
    skill: Literal["grammatik", "wortschatz", "lesen", "hoeren"]
    prompt: str = Field(min_length=1)
    options: list[Option] = Field(min_length=2)
    answer: Id
    explanation_tr: str | None = None  # içerik ekibinin açıklaması; test sırasında gönderilmez

    @model_validator(mode="after")
    def _check(self) -> PlacementItem:
        ids = [o.id for o in self.options]
        if len(ids) != len(set(ids)):
            raise ValueError(f"{self.id}: seçenek id'leri tekrar ediyor")
        if self.answer not in ids:
            raise ValueError(f"{self.id}: answer '{self.answer}' seçeneklerde yok")
        return self


class Meta(_Model):
    authors: list[str] = Field(min_length=1)
    origin: str
    review_status: str
    created_at: date | None = None


class PlacementBank(_Model):
    schema_version: Literal[1] = 1
    id: str
    block_size: int = Field(default=5, ge=2)
    start_level: LevelStr = "A2"
    meta: Meta
    items: list[PlacementItem] = Field(min_length=1)

    @model_validator(mode="after")
    def _check(self) -> PlacementBank:
        ids = [i.id for i in self.items]
        dup = {i for i in ids if ids.count(i) > 1}
        if dup:
            raise ValueError(f"madde id'leri tekrar ediyor: {', '.join(sorted(dup))}")
        if not self.levels():
            raise ValueError(f"hiçbir seviyede en az {self.block_size} madde yok")
        return self

    def by_id(self, item_id: str) -> PlacementItem | None:
        return next((i for i in self.items if i.id == item_id), None)

    def items_for(self, level: str) -> list[PlacementItem]:
        return [i for i in self.items if i.level == level]

    def levels(self) -> list[str]:
        """Bir blok dolduracak kadar maddesi olan seviyeler (A1→C1 sırasıyla)."""
        return [lv for lv in LEVELS if len(self.items_for(lv)) >= self.block_size]

    def first_level(self) -> str:
        """start_level'da blok yoksa ona en yakın (önce alttaki) kullanılabilir seviye."""
        available = self.levels()
        if self.start_level in available:
            return self.start_level
        start = LEVELS.index(self.start_level)
        return min(available, key=lambda lv: (abs(LEVELS.index(lv) - start), LEVELS.index(lv)))


def bank_path() -> Path:
    return Path(get_settings().content_dir) / "einstufung" / "items.yaml"


def load_bank(path: Path) -> PlacementBank:
    with path.open(encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    return PlacementBank.model_validate(data)


@lru_cache
def get_bank() -> PlacementBank:
    return load_bank(bank_path())


def public_item(item: PlacementItem) -> dict:
    """İstemciye giden biçim: doğru cevap ve seviye yok."""
    return {
        "id": item.id,
        "prompt": item.prompt,
        "options": [o.model_dump() for o in item.options],
    }
