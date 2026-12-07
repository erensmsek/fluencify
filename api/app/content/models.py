"""İçerik tabloları: tasks, exam_sets, strategy_cards (03 §4).

`content` sütunu doğrulanmış YAML'ın tamamını (cevap anahtarı dahil) JSONB olarak tutar.
İstemciye asla doğrudan gönderilmez; bkz. app/content/public.py.
"""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, String, Text, func
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class TaskRow(Base):
    __tablename__ = "tasks"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    task_type: Mapped[str] = mapped_column(String(32), index=True)
    exam_format: Mapped[str | None] = mapped_column(String(16), index=True)
    skill: Mapped[str] = mapped_column(String(16), index=True)
    level: Mapped[str] = mapped_column(String(2), index=True)
    topics: Mapped[list[str]] = mapped_column(ARRAY(Text), default=list)
    title: Mapped[str] = mapped_column(Text)
    content: Mapped[dict] = mapped_column(JSONB)
    review_status: Mapped[str] = mapped_column(String(32))
    is_example: Mapped[bool] = mapped_column(Boolean, default=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    content_hash: Mapped[str] = mapped_column(String(64))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class ExamSetRow(Base):
    __tablename__ = "exam_sets"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    kind: Mapped[str] = mapped_column(String(32))
    section: Mapped[str | None] = mapped_column(String(16))
    exam_format: Mapped[str] = mapped_column(String(16))
    title: Mapped[str] = mapped_column(Text)
    task_ids: Mapped[list[str]] = mapped_column(ARRAY(Text))
    rules: Mapped[dict] = mapped_column(JSONB)
    content: Mapped[dict] = mapped_column(JSONB)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    content_hash: Mapped[str] = mapped_column(String(64))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class StrategyCardRow(Base):
    __tablename__ = "strategy_cards"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)  # görev tipi kodu
    content: Mapped[dict] = mapped_column(JSONB)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    content_hash: Mapped[str] = mapped_column(String(64))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
