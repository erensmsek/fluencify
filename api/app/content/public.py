"""İstemciye giden görev modelleri (cevap anahtarı YOK).

Güvenlik ilkesi: Kara liste değil **beyaz liste**. Her item tipi için yalnızca
gösterilmesi gereken alanlar açıkça kopyalanır. Şemaya yeni bir cevap alanı
eklenirse burada yazılmadığı sürece istemciye asla gitmez.

Ayrıca:
- `order` parçaları karıştırılır (dosyadaki sıra çoğu zaman doğru sıradır).
- Ses/video `transcript`'i gönderilmez (Hören cevaplarını ele verir).
"""

from __future__ import annotations

import random
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field

from app.content.schema import (
    CategoryItem,
    GapSelectItem,
    MatchItem,
    OpenTextItem,
    OrderItem,
    ShortAnswerItem,
    SingleChoiceItem,
    SpeechItem,
    Task,
    TextSelectItem,
)
from app.content.task_type_rules import task_type_name


class OptionOut(BaseModel):
    id: str
    text: str


class _ItemOut(BaseModel):
    id: str
    prompt: str | None = None
    max_points: int


class SingleChoiceOut(_ItemOut):
    type: Literal["single_choice"] = "single_choice"
    options: list[OptionOut]


class GapOut(BaseModel):
    id: str
    options: list[OptionOut]


class GapSelectOut(_ItemOut):
    type: Literal["gap_select"] = "gap_select"
    text: str
    gaps: list[GapOut]


class OrderOut(_ItemOut):
    type: Literal["order"] = "order"
    parts: list[OptionOut]


class MatchOut(_ItemOut):
    type: Literal["match"] = "match"
    targets: list[OptionOut]
    options: list[OptionOut]


class CategoryOut(_ItemOut):
    type: Literal["category"] = "category"
    categories: list[OptionOut]
    statements: list[OptionOut]


class SegmentOut(BaseModel):
    id: str
    text: str
    selectable: bool


class TextSelectOut(_ItemOut):
    type: Literal["text_select"] = "text_select"
    segments: list[SegmentOut]
    select_count: int  # kaç segment işaretlenmeli (talimatta da yazar)


class ShortAnswerOut(_ItemOut):
    type: Literal["short_answer"] = "short_answer"
    max_words: int | None = None


class OpenTextOut(_ItemOut):
    type: Literal["open_text"] = "open_text"
    min_words: int | None = None
    max_words: int | None = None


class SpeechOut(_ItemOut):
    type: Literal["speech"] = "speech"


ItemOut = Annotated[
    SingleChoiceOut
    | GapSelectOut
    | OrderOut
    | MatchOut
    | CategoryOut
    | TextSelectOut
    | ShortAnswerOut
    | OpenTextOut
    | SpeechOut,
    Field(discriminator="type"),
]


class StimulusOut(BaseModel):
    id: str
    kind: str
    title: str | None = None
    body: str | None = None
    src: str | None = None
    alt: str | None = None
    data: dict | list | None = None


class TimingOut(BaseModel):
    work_seconds: int | None = None
    preview_seconds: int | None = None
    review_seconds: int | None = None
    prep_seconds: int | None = None
    answer_seconds: int | None = None
    stimulus_visible_seconds: int | None = None
    listen_count: int | None = None


class LastAttempt(BaseModel):
    raw_score: int | None
    max_score: int
    submitted_at: datetime | None


class TaskSummary(BaseModel):
    id: str
    task_type: str
    task_type_name: str | None
    exam_format: str | None
    skill: str
    level: str
    topics: list[str]
    title: str
    work_seconds: int | None
    max_score: int
    is_example: bool
    last_attempt: LastAttempt | None = None


class TaskList(BaseModel):
    items: list[TaskSummary]
    total: int
    limit: int
    offset: int


class TaskPublic(BaseModel):
    id: str
    task_type: str
    task_type_name: str | None
    exam_format: str | None
    skill: str
    level: str
    topics: list[str]
    title: str
    instructions: str
    timing: TimingOut
    stimulus: list[StimulusOut]
    items: list[ItemOut]
    max_score: int
    strategy_id: str | None


class StrategyCardOut(BaseModel):
    id: str
    title: str
    ziel: str
    schritte: list[str]
    typische_fehler: list[str]
    zeitmanagement: str | None
    redemittel: list[str]


# --------------------------------------------------------------------------- dönüştürücüler


def _opts(options) -> list[OptionOut]:
    return [OptionOut(id=o.id, text=o.text) for o in options]


def _order_hints(ids: list[str], answer: list[str]) -> int:
    """Karışık sıranın cevabı ne kadar ele verdiği: doğru yerdeki parça + doğru komşu ikili sayısı."""
    in_place = sum(a == b for a, b in zip(ids, answer, strict=True))
    pairs = set(zip(answer, answer[1:], strict=False))
    return in_place + sum(p in pairs for p in zip(ids, ids[1:], strict=False))


def _shuffled_parts(item: OrderItem, seed: str) -> list[OptionOut]:
    """Parçaları iyice karıştırır: mümkünse hiçbir parça doğru yerde, hiçbir ikili doğru sırada olmaz.

    Tohum sabit olduğundan aynı görev her istekte aynı karışık sırayla gelir.
    """
    parts = list(item.parts)
    rng = random.Random(f"{seed}:{item.id}")
    best, best_score = list(parts), _order_hints([p.id for p in parts], item.answer)
    for _ in range(500):
        rng.shuffle(parts)
        score = _order_hints([p.id for p in parts], item.answer)
        if score < best_score:
            best, best_score = list(parts), score
            if score == 0:
                break
    return _opts(best)


def public_item(item, task_id: str) -> ItemOut:
    base = {"id": item.id, "prompt": item.prompt, "max_points": item.max_points()}
    match item:
        case SingleChoiceItem():
            return SingleChoiceOut(**base, options=_opts(item.options))
        case GapSelectItem():
            gaps = [GapOut(id=g.id, options=_opts(g.options)) for g in item.gaps]
            return GapSelectOut(**base, text=item.text, gaps=gaps)
        case OrderItem():
            return OrderOut(**base, parts=_shuffled_parts(item, task_id))
        case MatchItem():
            return MatchOut(**base, targets=_opts(item.targets), options=_opts(item.options))
        case CategoryItem():
            return CategoryOut(
                **base, categories=_opts(item.categories), statements=_opts(item.statements)
            )
        case TextSelectItem():
            segs = [
                SegmentOut(id=s.id, text=s.text, selectable=s.selectable) for s in item.segments
            ]
            return TextSelectOut(**base, segments=segs, select_count=len(item.answer))
        case ShortAnswerItem():
            return ShortAnswerOut(**base, max_words=item.max_words)
        case OpenTextItem():
            return OpenTextOut(**base, min_words=item.min_words, max_words=item.max_words)
        case SpeechItem():
            return SpeechOut(**base)
    raise TypeError(f"bilinmeyen item tipi: {type(item).__name__}")  # pragma: no cover


def media_url(src: str | None) -> str | None:
    """content/media/ altındaki göreli yolu tarayıcı adresine çevirir (`/media/...`)."""
    return f"/media/{src.lstrip('/')}" if src else None


class TranscriptOut(BaseModel):
    stimulus_id: str
    kind: str
    transcript: str


class TranscriptList(BaseModel):
    items: list[TranscriptOut]


def public_task(task: Task) -> TaskPublic:
    return TaskPublic(
        id=task.id,
        task_type=task.task_type,
        task_type_name=task_type_name(task.task_type),
        exam_format=task.exam_format.value if task.exam_format else None,
        skill=task.skill.value,
        level=task.level.value,
        topics=task.topics,
        title=task.title,
        instructions=task.instructions,
        timing=TimingOut(**task.timing.model_dump()),
        stimulus=[
            StimulusOut(
                id=s.id,
                kind=s.kind.value,
                title=s.title,
                body=s.body,
                src=media_url(s.src),
                alt=s.alt,
                data=s.data,
            )
            for s in task.stimulus
        ],
        items=[public_item(i, task.id) for i in task.items],
        max_score=task.max_score(),
        strategy_id=task.strategy_id,
    )
