"""Gönderim tabloları: submissions, feedback, error_annotations (03 §4, P04-T04).

`submissions.status` durum makinesi:

    queued ─► transcribing (yalnızca speaking) ─► analyzing ─► done
       │             │                               │
       └─────────────┴───────────► failed ◄──────────┘
                                     │ retry (attempts_count < 3) ─► queued

`attempts_count`, worker'ın bu gönderimi kaç kez işlemeye başladığını sayar.
Metin hiçbir durumda silinmez veya değiştirilmez (başarısız işte de korunur).
"""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base

STATUS_QUEUED = "queued"
STATUS_TRANSCRIBING = "transcribing"
STATUS_ANALYZING = "analyzing"
STATUS_DONE = "done"
STATUS_FAILED = "failed"
IN_PROGRESS = (STATUS_TRANSCRIBING, STATUS_ANALYZING)
MAX_PROCESSING_ATTEMPTS = 3

# "Feedback melden" gerekçeleri (P04-T07); arayüz metinleri de.json → schreiben.feedback.melden
REPORT_REASONS = ("bewertung", "fehlermarkierung", "unverstaendlich", "sonstiges")
MAX_REPORT_COMMENT_CHARS = 1000


class Submission(Base):
    __tablename__ = "submissions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    attempt_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("attempts.id", ondelete="CASCADE"), index=True
    )
    kind: Mapped[str] = mapped_column(String(16))  # writing | speaking
    text: Mapped[str | None] = mapped_column(Text)
    audio_path: Mapped[str | None] = mapped_column(Text)  # P05
    transcript: Mapped[str | None] = mapped_column(Text)  # P05
    duration_sec: Mapped[float | None] = mapped_column(Float)  # P05
    status: Mapped[str] = mapped_column(String(16), default=STATUS_QUEUED, index=True)
    attempts_count: Mapped[int] = mapped_column(Integer, default=0)
    error_code: Mapped[str | None] = mapped_column(String(64))
    locked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    feedback: Mapped["Feedback | None"] = relationship(
        back_populates="submission", cascade="all, delete-orphan", uselist=False
    )


class Feedback(Base):
    __tablename__ = "feedback"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    submission_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("submissions.id", ondelete="CASCADE"), unique=True
    )
    score: Mapped[int | None] = mapped_column(Integer)  # 0–5
    # kritere göre puan ve yorum; ayrıca strengths / improvements / redemittel (04 §4)
    criteria: Mapped[dict] = mapped_column(JSONB, default=dict)
    summary: Mapped[str | None] = mapped_column(Text)
    improved_version: Mapped[str | None] = mapped_column(Text)
    provider: Mapped[str | None] = mapped_column(String(32))
    model: Mapped[str | None] = mapped_column(String(128))
    latency_ms: Mapped[int | None] = mapped_column(Integer)
    from_cache: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    submission: Mapped[Submission] = relationship(back_populates="feedback")
    annotations: Mapped[list["ErrorAnnotation"]] = relationship(
        back_populates="feedback",
        cascade="all, delete-orphan",
        order_by="ErrorAnnotation.start",
    )


class ErrorAnnotation(Base):
    __tablename__ = "error_annotations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    feedback_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("feedback.id", ondelete="CASCADE"), index=True
    )
    start: Mapped[int] = mapped_column(Integer)
    end: Mapped[int] = mapped_column(Integer)
    # grammatik | rechtschreibung | zeichensetzung | wortschatz | kohaerenz | aufgabe
    category: Mapped[str] = mapped_column(String(32))
    source: Mapped[str] = mapped_column(String(16))  # languagetool | llm
    original: Mapped[str] = mapped_column(Text)
    suggestion: Mapped[str | None] = mapped_column(Text)
    explanation: Mapped[str | None] = mapped_column(Text)

    feedback: Mapped[Feedback] = relationship(back_populates="annotations")


class FeedbackReport(Base):
    """Öğrencinin KI-Einschätzung'u hatalı bulduğunu bildirmesi (P04-T07, "Feedback melden").

    Kalibrasyon ve istem iyileştirmesi (P04-T02) için okunur; öğrenciye geri gösterilmez.
    """

    __tablename__ = "feedback_reports"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    submission_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("submissions.id", ondelete="CASCADE"), index=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    reason: Mapped[str] = mapped_column(String(32))  # REPORT_REASONS
    comment: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
