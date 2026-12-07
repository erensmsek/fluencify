"""Gönderim API'sinin istek/yanıt modelleri (P04-T04)."""

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

MAX_TEXT_CHARS = 10_000


class WritingSubmissionCreate(BaseModel):
    attempt_id: uuid.UUID
    text: str = Field(max_length=MAX_TEXT_CHARS)


class SubmissionCreated(BaseModel):
    id: uuid.UUID
    status: str


class AnnotationOut(BaseModel):
    start: int
    end: int
    category: str
    source: str
    original: str
    suggestion: str | None
    explanation: str | None


class FeedbackOut(BaseModel):
    # Arayüzde her zaman "KI-Einschätzung" olarak etiketlenir (CLAUDE.md §3).
    score: int | None
    criteria: dict[str, Any]
    summary: str | None
    improved_version: str | None
    provider: str | None
    model: str | None
    from_cache: bool
    annotations: list[AnnotationOut]


class SubmissionOut(BaseModel):
    id: uuid.UUID
    attempt_id: uuid.UUID
    kind: str
    status: str
    text: str | None
    error_code: str | None
    attempts_count: int
    can_retry: bool
    created_at: datetime
    finished_at: datetime | None
    feedback: FeedbackOut | None = None
