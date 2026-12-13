"""Gönderim API'sinin istek/yanıt modelleri (P04-T04)."""

import uuid
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

from app.submissions.models import MAX_REPORT_COMMENT_CHARS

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


class SpeechMetricsOut(BaseModel):
    # Arayüzde "Flüssigkeit (Schätzung)"; telaffuz ölçülmez (04 §5).
    speaking_seconds: float
    word_count: int
    words_per_minute: float
    pause_count: int
    long_pause_count: int
    filler_count: int
    speaking_time_ratio: float
    mean_word_confidence: float | None
    fluency_band: str
    fillers: list[str] = []
    # [Wort, Start, Ende] in Sekunden: Pausen im Transkript anzeigen (P05-T07)
    words: list[tuple[str, float, float]] = []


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
    # Konuşma (P05): transkript ve metrikler STT'den hemen sonra gelir (değerlendirme bitmeden)
    transcript: str | None = None
    duration_sec: float | None = None
    speech_metrics: SpeechMetricsOut | None = None
    # Bu kullanıcı geri bildirimi daha önce "Feedback melden" ile bildirdi mi? (P04-T07)
    reported: bool = False


class FeedbackReportCreate(BaseModel):
    # models.REPORT_REASONS ile aynı tutulmalı
    reason: Literal["bewertung", "fehlermarkierung", "unverstaendlich", "sonstiges"]
    comment: str | None = Field(default=None, max_length=MAX_REPORT_COMMENT_CHARS)


class FeedbackReportCreated(BaseModel):
    id: uuid.UUID
