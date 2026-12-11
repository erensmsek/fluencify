"""Deneme tabloları: attempts, item_responses (03 §4)."""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


class Attempt(Base):
    __tablename__ = "attempts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    task_id: Mapped[str] = mapped_column(String(64), ForeignKey("tasks.id"), index=True)
    mode: Mapped[str] = mapped_column(
        String(16), default="practice"
    )  # practice | exam | assignment
    exam_session_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))  # P06
    assignment_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))  # P08
    status: Mapped[str] = mapped_column(String(16), default="started")  # started | submitted
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    raw_score: Mapped[int | None] = mapped_column(Integer)
    max_score: Mapped[int] = mapped_column(Integer, default=0)
    # Sınav modu tek dinleme kuralı (P03-T03): stimulus_id → ilk çalınma anı (ISO 8601).
    # Değer bir kez yazılır; sayfa yenilense bile ses yeniden çalınmaz.
    audio_played_at: Mapped[dict | None] = mapped_column(JSONB)

    responses: Mapped[list["ItemResponse"]] = relationship(
        back_populates="attempt", cascade="all, delete-orphan"
    )


class ItemResponse(Base):
    __tablename__ = "item_responses"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    attempt_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("attempts.id", ondelete="CASCADE"), index=True
    )
    item_id: Mapped[str] = mapped_column(String(64))
    response: Mapped[dict | list | str | None] = mapped_column(JSONB)
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False)
    points: Mapped[int] = mapped_column(Integer, default=0)
    max_points: Mapped[int] = mapped_column(Integer, default=0)
    needs_review: Mapped[bool] = mapped_column(Boolean, default=False)

    attempt: Mapped[Attempt] = relationship(back_populates="responses")
