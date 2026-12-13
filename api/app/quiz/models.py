"""Quiz tanımı ve biten canlı oturumların kaydı (P12-T01/T02)."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class Quiz(Base):
    __tablename__ = "quizzes"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    teacher_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    title: Mapped[str] = mapped_column(String(150))
    question_seconds: Mapped[int] = mapped_column(Integer, default=20)
    # Oluşturma anındaki soru kopyaları (içerik sonradan değişse de quiz aynı kalır):
    # [{key, task_id, item_id, gap_id, prompt, options: [{id, text}], answer}]
    questions: Mapped[list] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class QuizRun(Base):
    """Biten canlı oturum: sıralama ve soru istatistikleri (rapor ve demo verisi için)."""

    __tablename__ = "quiz_runs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    quiz_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("quizzes.id", ondelete="CASCADE"), index=True
    )
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    # [{rank, nickname, score, correct}]
    leaderboard: Mapped[list] = mapped_column(JSONB)
    # [{key, prompt, correct, answered, players}]
    question_stats: Mapped[list] = mapped_column(JSONB)
