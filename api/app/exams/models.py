"""exam_sessions tablosu (P06-T01)."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class ExamSession(Base):
    __tablename__ = "exam_sessions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    exam_set_id: Mapped[str] = mapped_column(String(64), ForeignKey("exam_sets.id"), index=True)
    status: Mapped[str] = mapped_column(String(16), default="active")  # active | finished
    # Görev sırası oturum başında sabitlenir (set sonradan değişse de oturum bozulmaz).
    task_ids: Mapped[list] = mapped_column(JSONB)
    current_index: Mapped[int] = mapped_column(Integer, default=0)
    current_attempt_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    current_deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Geçerli görevin ara kaydedilmiş cevapları (POST .../answer); görev kapanınca puanlanır.
    draft: Mapped[dict | None] = mapped_column(JSONB)
    # Demo hızlandırması (?speed=10, yalnızca DEMO_MODE): süreler bu sayıya bölünür.
    speed: Mapped[int] = mapped_column(Integer, default=1)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    raw_score: Mapped[int | None] = mapped_column(Integer)
    max_score: Mapped[int] = mapped_column(Integer, default=0)
