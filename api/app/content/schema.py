"""İçerik şeması (schema_version 1).

Tanım: docs/02-icerik-modeli-ve-mufredat.md §3–§5 ve §8.
YAML dosyaları bu modellerle doğrulanır. Göreve özgü kurallar (item sayısı,
metin uzunluğu) ayrıca `task_type_rules.py` içinde kontrol edilir.

Önemli: Bu modeller cevap anahtarını İÇERİR. İstemciye giden yanıtlarda
asla bu modeller değil, `public.py` içindeki modeller kullanılır.
"""

from __future__ import annotations

import datetime as dt
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

SCHEMA_VERSION = 1


class _Model(BaseModel):
    # Yazım hatası olan alanlar sessizce yok sayılmasın, hata versin.
    model_config = ConfigDict(extra="forbid")


# --------------------------------------------------------------------------- enum'lar


class Skill(StrEnum):
    LESEN = "lesen"
    HOEREN = "hoeren"
    SCHREIBEN = "schreiben"
    SPRECHEN = "sprechen"
    WORTSCHATZ = "wortschatz"
    GRAMMATIK = "grammatik"


class Level(StrEnum):
    A1 = "A1"
    A2 = "A2"
    B1 = "B1"
    B2 = "B2"
    C1 = "C1"


class ExamFormat(StrEnum):
    DIGITAL = "digital"
    PAPIER = "papier"


class ReviewStatus(StrEnum):
    DRAFT = "draft"
    AUTO_CHECKED = "auto_checked"
    FORMAT_REVIEWED = "format_reviewed"
    APPROVED = "approved"


REVIEW_ORDER = [
    ReviewStatus.DRAFT,
    ReviewStatus.AUTO_CHECKED,
    ReviewStatus.FORMAT_REVIEWED,
    ReviewStatus.APPROVED,
]


class Origin(StrEnum):
    ORIGINAL = "original"
    AI_DRAFT = "ai_draft"
    ADAPTED_OPEN = "adapted_open"


class StimulusKind(StrEnum):
    TEXT = "text"
    AUDIO = "audio"
    VIDEO = "video"
    IMAGE = "image"
    CHART = "chart"
    SLIDE = "slide"


TOPICS = {
    # TestDaF konu alanları
    "geistes_sozialwiss",
    "naturwiss",
    "technik",
    "wirtschaft",
    "medizin",
    "umwelt",
    "bildung",
    "gesellschaft",
    "digitalisierung",
    "hochschule_alltag",
    "forschung",
    "kultur",
    # A1–B1
    "alltag",
    "familie",
    "wohnen",
    "essen",
    "reisen",
    "arbeit",
    "freizeit",
    "gesundheit",
    "einkaufen",
}

Id = Annotated[str, Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")]


# --------------------------------------------------------------------------- yardımcılar


class Option(_Model):
    id: Id
    text: str = Field(min_length=1)


def _unique(ids: list[str], what: str) -> None:
    seen: set[str] = set()
    for i in ids:
        if i in seen:
            raise ValueError(f"{what}: '{i}' birden fazla kez kullanılmış")
        seen.add(i)


def _check_ref(value: str, allowed: set[str], what: str) -> None:
    if value not in allowed:
        raise ValueError(f"{what}: '{value}' mevcut değil (geçerli: {', '.join(sorted(allowed))})")


# --------------------------------------------------------------------------- item tipleri


class _ItemBase(_Model):
    id: Id
    prompt: str | None = None
    explanation: str | None = None  # alıştırma modunda gösterilir

    def max_points(self) -> int:  # pragma: no cover - alt sınıflarda tanımlı
        raise NotImplementedError


class SingleChoiceItem(_ItemBase):
    type: Literal["single_choice"]
    options: list[Option] = Field(min_length=2)
    answer: Id

    @model_validator(mode="after")
    def _check(self) -> SingleChoiceItem:
        _unique([o.id for o in self.options], "options")
        _check_ref(self.answer, {o.id for o in self.options}, "answer")
        return self

    def max_points(self) -> int:
        return 1


class Gap(_Model):
    id: Id
    options: list[Option] = Field(min_length=2)


class GapSelectItem(_ItemBase):
    """Metin içinde boşluklar. `text` içinde her boşluk `{{gap_id}}` ile işaretlenir."""

    type: Literal["gap_select"]
    text: str = Field(min_length=1)
    gaps: list[Gap] = Field(min_length=1)
    answer: dict[str, Id]

    @model_validator(mode="after")
    def _check(self) -> GapSelectItem:
        gap_ids = [g.id for g in self.gaps]
        _unique(gap_ids, "gaps")
        for g in self.gaps:
            _unique([o.id for o in g.options], f"gaps.{g.id}.options")
            if "{{" + g.id + "}}" not in self.text:
                raise ValueError(f"text içinde '{{{{{g.id}}}}}' işareti yok")
        if set(self.answer) != set(gap_ids):
            raise ValueError("answer her boşluk için tam bir cevap içermeli")
        for g in self.gaps:
            _check_ref(self.answer[g.id], {o.id for o in g.options}, f"answer.{g.id}")
        return self

    def max_points(self) -> int:
        return len(self.gaps)


class Part(_Model):
    id: Id
    text: str = Field(min_length=1)


class OrderItem(_ItemBase):
    """Parçaları sıralama. Puan: doğru konumlanan parça başına 1 (02 §5)."""

    type: Literal["order"]
    parts: list[Part] = Field(min_length=3)
    answer: list[Id]

    @model_validator(mode="after")
    def _check(self) -> OrderItem:
        ids = [p.id for p in self.parts]
        _unique(ids, "parts")
        if sorted(self.answer) != sorted(ids):
            raise ValueError("answer, parts içindeki her parçayı tam bir kez içermeli")
        return self

    def max_points(self) -> int:
        return len(self.parts)


class MatchItem(_ItemBase):
    """Hedeflere seçenek atama (n'den m). Bir seçenek en fazla bir kez kullanılır."""

    type: Literal["match"]
    targets: list[Option] = Field(min_length=1)
    options: list[Option] = Field(min_length=1)
    answer: dict[str, Id]

    @model_validator(mode="after")
    def _check(self) -> MatchItem:
        target_ids = [t.id for t in self.targets]
        option_ids = {o.id for o in self.options}
        _unique(target_ids, "targets")
        _unique([o.id for o in self.options], "options")
        if len(self.options) < len(self.targets):
            raise ValueError("options sayısı targets sayısından az olamaz")
        if set(self.answer) != set(target_ids):
            raise ValueError("answer her hedef için tam bir cevap içermeli")
        for t, o in self.answer.items():
            _check_ref(o, option_ids, f"answer.{t}")
        _unique(list(self.answer.values()), "answer (bir seçenek yalnızca bir kez)")
        return self

    def max_points(self) -> int:
        return len(self.targets)


class CategoryItem(_ItemBase):
    """Her ifade için bir kategori seçimi (tablo)."""

    type: Literal["category"]
    categories: list[Option] = Field(min_length=2)
    statements: list[Option] = Field(min_length=1)
    answer: dict[str, Id]

    @model_validator(mode="after")
    def _check(self) -> CategoryItem:
        cat_ids = {c.id for c in self.categories}
        stmt_ids = [s.id for s in self.statements]
        _unique([c.id for c in self.categories], "categories")
        _unique(stmt_ids, "statements")
        if set(self.answer) != set(stmt_ids):
            raise ValueError("answer her ifade için tam bir cevap içermeli")
        for s, c in self.answer.items():
            _check_ref(c, cat_ids, f"answer.{s}")
        return self

    def max_points(self) -> int:
        return len(self.statements)


class Segment(_Model):
    id: Id
    text: str = Field(min_length=1)
    selectable: bool = True


class TextSelectItem(_ItemBase):
    """Metindeki cümle/kelimeleri işaretleme. Puan: doğru − fazla (en az 0)."""

    type: Literal["text_select"]
    segments: list[Segment] = Field(min_length=2)
    answer: list[Id] = Field(min_length=1)

    @model_validator(mode="after")
    def _check(self) -> TextSelectItem:
        _unique([s.id for s in self.segments], "segments")
        _unique(self.answer, "answer")
        selectable = {s.id for s in self.segments if s.selectable}
        for a in self.answer:
            _check_ref(a, selectable, "answer (seçilebilir segment)")
        return self

    def max_points(self) -> int:
        return len(self.answer)


class ShortAnswerItem(_ItemBase):
    """Kısa cevap. Puanlama: 02 §5.1 (normalleştirme, kabul listesi, anahtar kelime, tolerans)."""

    type: Literal["short_answer"]
    accepted: list[str] = Field(default_factory=list)
    keywords_all: list[str] = Field(default_factory=list)
    keywords_any: list[str] = Field(default_factory=list)
    max_words: int | None = Field(default=None, ge=1)

    @model_validator(mode="after")
    def _check(self) -> ShortAnswerItem:
        if not self.accepted and not self.keywords_all:
            raise ValueError("short_answer için 'accepted' veya 'keywords_all' gerekli")
        return self

    def max_points(self) -> int:
        return 1


class OpenTextItem(_ItemBase):
    """Serbest yazma. Puanlama P04'te (rubric_ai)."""

    type: Literal["open_text"]
    min_words: int | None = Field(default=None, ge=1)
    max_words: int | None = Field(default=None, ge=1)

    def max_points(self) -> int:
        return 0  # otomatik puanlanmaz


class SpeechItem(_ItemBase):
    """Konuşma kaydı. Puanlama P05'te (rubric_ai + akıcılık)."""

    type: Literal["speech"]

    def max_points(self) -> int:
        return 0  # otomatik puanlanmaz


Item = Annotated[
    SingleChoiceItem
    | GapSelectItem
    | OrderItem
    | MatchItem
    | CategoryItem
    | TextSelectItem
    | ShortAnswerItem
    | OpenTextItem
    | SpeechItem,
    Field(discriminator="type"),
]

AUTO_SCORED_TYPES = {
    "single_choice",
    "gap_select",
    "order",
    "match",
    "category",
    "text_select",
    "short_answer",
}


# --------------------------------------------------------------------------- görev


class Stimulus(_Model):
    id: Id
    kind: StimulusKind
    title: str | None = None
    body: str | None = None  # metin
    src: str | None = None  # medya dosyası, content/media/ altına göre
    transcript: str | None = None  # ses/video için zorunlu (validate aşamasında)
    alt: str | None = None  # görsel açıklaması (erişilebilirlik)
    data: dict | list | None = None  # grafik verisi (LLM grafiği bu veriden okur)

    @model_validator(mode="after")
    def _check(self) -> Stimulus:
        if self.kind == StimulusKind.TEXT and not self.body:
            raise ValueError("text stimulus için 'body' gerekli")
        if self.kind != StimulusKind.TEXT and not self.src and self.data is None:
            raise ValueError(f"{self.kind} stimulus için 'src' (veya grafik için 'data') gerekli")
        if self.kind in (StimulusKind.AUDIO, StimulusKind.VIDEO) and not self.transcript:
            raise ValueError(f"{self.kind} stimulus için 'transcript' zorunlu")
        return self


class Timing(_Model):
    work_seconds: int | None = Field(default=None, ge=1)
    preview_seconds: int | None = Field(default=None, ge=0)
    review_seconds: int | None = Field(default=None, ge=0)
    prep_seconds: int | None = Field(default=None, ge=0)
    answer_seconds: int | None = Field(default=None, ge=1)
    stimulus_visible_seconds: int | None = Field(default=None, ge=1)
    listen_count: int | None = Field(default=None, ge=1, le=3)


class Scoring(_Model):
    mode: Literal["auto", "short_answer", "rubric_ai"] = "auto"
    rubric_id: str | None = None

    @model_validator(mode="after")
    def _check(self) -> Scoring:
        if self.mode == "rubric_ai" and not self.rubric_id:
            raise ValueError("rubric_ai için 'rubric_id' gerekli")
        return self


class Meta(_Model):
    origin: Origin
    authors: list[str] = Field(default_factory=list)
    review_status: ReviewStatus = ReviewStatus.DRAFT
    reviewed_by: list[str] = Field(default_factory=list)
    license: str = "internal"
    source_refs: list[str] = Field(default_factory=list)
    created_at: dt.date

    @model_validator(mode="after")
    def _check(self) -> Meta:
        if self.origin == Origin.ADAPTED_OPEN and not self.source_refs:
            raise ValueError("adapted_open içerik için 'source_refs' (kaynak + lisans) zorunlu")
        return self


class Task(_Model):
    id: Id
    schema_version: Literal[1] = SCHEMA_VERSION
    task_type: str = Field(min_length=2)
    exam_format: ExamFormat | None = None
    skill: Skill
    level: Level
    topics: list[str] = Field(default_factory=list)
    title: str = Field(min_length=1)
    instructions: str = Field(min_length=1)
    timing: Timing = Field(default_factory=Timing)
    stimulus: list[Stimulus] = Field(default_factory=list)
    items: list[Item] = Field(min_length=1)
    scoring: Scoring = Field(default_factory=Scoring)
    strategy_id: str | None = None
    meta: Meta

    @model_validator(mode="after")
    def _check(self) -> Task:
        _unique([s.id for s in self.stimulus], "stimulus")
        _unique([i.id for i in self.items], "items")
        unknown = [t for t in self.topics if t not in TOPICS]
        if unknown:
            raise ValueError(f"bilinmeyen konu(lar): {', '.join(unknown)} (bkz. 02 §7)")
        return self

    def max_score(self) -> int:
        return sum(i.max_points() for i in self.items)

    def item_by_id(self, item_id: str):
        return next((i for i in self.items if i.id == item_id), None)


# --------------------------------------------------------------------------- sınav seti


class ExamRules(_Model):
    enforce_timing: bool = True
    timing_scope: Literal["task", "section"] = "task"
    section_seconds: int | None = Field(default=None, ge=1)
    transfer_seconds: int | None = Field(default=None, ge=1)
    allow_back: bool = False
    auto_advance: bool = True
    show_solutions: Literal["after_finish", "never", "after_each"] = "after_finish"

    @model_validator(mode="after")
    def _check(self) -> ExamRules:
        if self.timing_scope == "section" and not self.section_seconds:
            raise ValueError("timing_scope: section için 'section_seconds' gerekli")
        return self


class ExamSet(_Model):
    id: Id
    kind: Literal["section_simulation", "full_exam", "practice_set"]
    section: Skill | None = None
    exam_format: ExamFormat = ExamFormat.DIGITAL
    title: str = Field(min_length=1)
    tasks: list[Id] = Field(min_length=1)
    rules: ExamRules = Field(default_factory=ExamRules)
    score_estimate: Literal["linear_v1", "papier_linear_v1"] = "linear_v1"


# --------------------------------------------------------------------------- strateji kartı


class StrategyCard(_Model):
    """Her görev tipi için çözüm stratejisi (05 §6). Sade Almanca yazılır."""

    id: str = Field(min_length=2)  # görev tipi kodu, ör. LES-3
    title: str = Field(min_length=1)
    ziel: str = Field(min_length=1)  # görevin amacı
    schritte: list[str] = Field(min_length=1)  # adım adım strateji
    typische_fehler: list[str] = Field(default_factory=list)
    zeitmanagement: str | None = None
    redemittel: list[str] = Field(default_factory=list)  # Schreiben/Sprechen
