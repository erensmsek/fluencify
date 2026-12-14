"""placement_attempts ve placement_answers tabloları (P18-T03)."""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class PlacementAttempt(Base):
    __tablename__ = "placement_attempts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    bank_id: Mapped[str] = mapped_column(String(64))
    # in_progress → completed (bütün bloklar cevaplandı) → finished (POST .../finish)
    status: Mapped[str] = mapped_column(String(16), default="in_progress")
    # Sunulan bloklar sırayla: [{"level": "A2", "item_ids": [...]}, ...]; yarıda kalan test
    # aynı maddelerle sürer.
    blocks: Mapped[list] = mapped_column(JSONB, default=list)
    result_level: Mapped[str | None] = mapped_column(String(2))
    ceiling_reached: Mapped[bool] = mapped_column(Boolean, default=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class PlacementAnswer(Base):
    __tablename__ = "placement_answers"
    __table_args__ = (UniqueConstraint("attempt_id", "item_id", name="uq_placement_answer_item"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    attempt_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("placement_attempts.id", ondelete="CASCADE"), index=True
    )
    item_id: Mapped[str] = mapped_column(String(64))
    level: Mapped[str] = mapped_column(String(2))
    option_id: Mapped[str] = mapped_column(String(16))
    correct: Mapped[bool] = mapped_column(Boolean)
    answered_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
