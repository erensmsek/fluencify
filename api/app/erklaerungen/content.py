"""Konu anlatımları: content/erklaerungen/<id>.yaml (P22-T02, vitrin).

Anlatımlar veritabanına seed edilmez; dosyadan okunur ve süreç boyunca önbellekte tutulur
(seviye testi bankası gibi). Mini kontrolün doğru cevapları yalnızca sunucuda kalır.
"""

from __future__ import annotations

from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Annotated, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from app.core.config import get_settings

LEVELS: tuple[str, ...] = ("A1", "A2", "B1", "B2", "C1")
LevelStr = Literal["A1", "A2", "B1", "B2", "C1"]
Category = Literal["grammatik", "wortschatz", "akademisch", "pruefung"]
CATEGORIES: tuple[str, ...] = ("grammatik", "wortschatz", "akademisch", "pruefung")
Slug = Annotated[str, Field(min_length=1, max_length=64, pattern=r"^[a-z0-9][a-z0-9-]*$")]


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


# --------------------------------------------------------------------------- bloklar


class TextBlock(_Model):
    type: Literal["text"]
    text: str = Field(min_length=1)  # **kalın** desteklenir


class TableBlock(_Model):
    type: Literal["table"]
    caption: str | None = None
    header: list[str] = Field(min_length=1)
    rows: list[list[str]] = Field(min_length=1)

    @model_validator(mode="after")
    def _check(self) -> TableBlock:
        for i, row in enumerate(self.rows, 1):
            if len(row) != len(self.header):
                raise ValueError(f"tablo satırı {i}: {len(row)} hücre, başlıkta {len(self.header)}")
        return self


class ExampleBlock(_Model):
    type: Literal["example"]
    text: str = Field(min_length=1)
    highlight: list[str] = Field(default_factory=list)  # cümlede vurgulanacak parçalar
    note: str | None = None

    @model_validator(mode="after")
    def _check(self) -> ExampleBlock:
        for h in self.highlight:
            if h not in self.text:
                raise ValueError(f"vurgu '{h}' cümlede yok: {self.text}")
        return self


class MerkeBlock(_Model):
    type: Literal["merke"]
    title: str | None = None
    text: str = Field(min_length=1)


class FehlerBlock(_Model):
    type: Literal["fehler"]
    wrong: str = Field(min_length=1)
    right: str = Field(min_length=1)
    note: str | None = None


class HinweisTrBlock(_Model):
    """İçerik ekibinin Türkçe konu anlatımı (P22-T02 `hinweis_tr`); arayüzde ayrı kutuda."""

    type: Literal["hinweis_tr"]
    text: str = Field(min_length=1)


Block = Annotated[
    TextBlock | TableBlock | ExampleBlock | MerkeBlock | FehlerBlock | HinweisTrBlock,
    Field(discriminator="type"),
]


# --------------------------------------------------------------------------- mini kontrol


class Option(_Model):
    id: str = Field(min_length=1, max_length=16)
    text: str = Field(min_length=1)


class CheckItem(_Model):
    id: Slug
    prompt: str = Field(min_length=1)
    options: list[Option] = Field(min_length=2)
    answer: str
    explanation: str = Field(min_length=1)
    block: int | None = Field(default=None, ge=0)  # yanlışta geri dönülecek blok (0'dan)

    @model_validator(mode="after")
    def _check(self) -> CheckItem:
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
    source: str | None = None  # ör. "content-inbox/emir/… · Alıştırma 3"


class Erklaerung(_Model):
    schema_version: Literal[1] = 1
    id: Slug
    title: str = Field(min_length=1)
    level: LevelStr
    category: Category
    summary: str = Field(min_length=1)
    topics: list[str] = Field(default_factory=list)
    related_tasks: list[str] = Field(default_factory=list)  # "Jetzt üben" bağlantıları
    blocks: list[Block] = Field(min_length=1)
    check: list[CheckItem] = Field(min_length=3, max_length=8)
    meta: Meta

    @model_validator(mode="after")
    def _check(self) -> Erklaerung:
        ids = [c.id for c in self.check]
        if len(ids) != len(set(ids)):
            raise ValueError("mini kontrol id'leri tekrar ediyor")
        for c in self.check:
            if c.block is not None and c.block >= len(self.blocks):
                raise ValueError(f"{c.id}: block {c.block} yok ({len(self.blocks)} blok var)")
        return self

    def check_item(self, item_id: str) -> CheckItem | None:
        return next((c for c in self.check if c.id == item_id), None)

    def search_text(self) -> str:
        return " ".join([self.title, self.summary, *self.topics]).casefold()


class ContentError(Exception):
    pass


def content_dir() -> Path:
    return Path(get_settings().content_dir) / "erklaerungen"


def load_file(path: Path) -> Erklaerung:
    with path.open(encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    try:
        doc = Erklaerung.model_validate(data)
    except ValidationError as exc:
        raise ContentError(f"{path.name}: {exc}") from exc
    if doc.id != path.stem:
        raise ContentError(f"{path.name}: id '{doc.id}' dosya adıyla aynı olmalı")
    return doc


def load_all(directory: Path) -> list[Erklaerung]:
    """Klasördeki bütün anlatımlar; seviye (A1→C1) ve başlığa göre sıralı."""
    docs = [load_file(p) for p in sorted(directory.glob("*.yaml")) if not p.name.startswith("_")]
    return sorted(docs, key=lambda d: (LEVELS.index(d.level), d.title.casefold()))


@lru_cache
def get_all() -> tuple[Erklaerung, ...]:
    return tuple(load_all(content_dir()))


def get_one(erklaerung_id: str) -> Erklaerung | None:
    return next((d for d in get_all() if d.id == erklaerung_id), None)


def public_doc(doc: Erklaerung) -> dict:
    """İstemciye giden biçim: mini kontrolün cevapları ve açıklamaları yok."""
    data = doc.model_dump(mode="json", exclude={"check", "meta", "schema_version"})
    data["check"] = [
        {"id": c.id, "prompt": c.prompt, "options": [o.model_dump() for o in c.options]}
        for c in doc.check
    ]
    return data
