"""Deneme API'sinin istek/yanıt modelleri (P02-T05)."""

import uuid
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class AttemptCreate(BaseModel):
    task_id: str
    mode: Literal["practice"] = "practice"  # exam: P06, assignment: P08


class AttemptOut(BaseModel):
    id: uuid.UUID
    task_id: str
    mode: str
    status: str
    started_at: datetime


class AttemptSubmit(BaseModel):
    # item_id → cevap. Biçim item tipine göre değişir (02 §4); bozuk cevap 0 puan alır.
    responses: dict[str, Any] = Field(default_factory=dict)


class ItemResult(BaseModel):
    item_id: str
    type: str
    response: Any = None
    points: int
    max_points: int
    is_correct: bool
    needs_review: bool
    auto_scored: bool
    # Yalnızca alıştırma modunda doldurulur.
    solution: Any = None
    explanation: str | None = None


class AttemptResult(BaseModel):
    id: uuid.UUID
    task_id: str
    mode: str
    status: str
    started_at: datetime
    submitted_at: datetime | None
    raw_score: int | None
    max_score: int
    items: list[ItemResult]


class AttemptSummary(BaseModel):
    id: uuid.UUID
    task_id: str
    task_title: str
    task_type: str
    skill: str
    level: str
    raw_score: int | None
    max_score: int
    submitted_at: datetime | None


class AttemptHistory(BaseModel):
    items: list[AttemptSummary]
