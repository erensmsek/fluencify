"""erklaerung_views tablosu (P22-T03): kim hangi anlatımı okudu, mini kontrolde ne yaptı."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class ErklaerungView(Base):
    __tablename__ = "erklaerung_views"
    __table_args__ = (UniqueConstraint("user_id", "erklaerung_id", name="uq_erklaerung_view_user"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    erklaerung_id: Mapped[str] = mapped_column(String(64))
    view_count: Mapped[int] = mapped_column(Integer, default=1)
    first_viewed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    last_viewed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    # Son mini kontrol (P22-T06); hiç çözülmediyse boş.
    check_correct: Mapped[int | None] = mapped_column(Integer)
    check_total: Mapped[int | None] = mapped_column(Integer)
    checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
