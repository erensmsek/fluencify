import enum
import uuid
from datetime import date, datetime

from sqlalchemy import Date, DateTime, Enum, Integer, SmallInteger, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class Role(enum.StrEnum):
    LERNENDE = "lernende"
    LEHRKRAFT = "lehrkraft"
    ADMIN = "admin"


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    display_name: Mapped[str] = mapped_column(String(100))
    role: Mapped[Role] = mapped_column(
        Enum(Role, name="user_role", values_callable=lambda e: [m.value for m in e]),
        default=Role.LERNENDE,
    )
    failed_logins: Mapped[int] = mapped_column(Integer, default=0)
    locked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    target_tdn: Mapped[int | None] = mapped_column(SmallInteger)
    exam_date: Mapped[date | None] = mapped_column(Date)
    # P06-T07: bölüm bazında hedef ({"schreiben": 5}); yoksa genel target_tdn geçerli.
    target_tdn_by_skill: Mapped[dict[str, int] | None] = mapped_column(JSONB)
    self_level: Mapped[str | None] = mapped_column(String(2))  # öz değerlendirme A1–C1
    # P18: seviye testi sonucu veya elle seçilen seviye (A1–C1); kaynak: placement | manual
    level: Mapped[str | None] = mapped_column(String(2))
    level_source: Mapped[str | None] = mapped_column(String(16))
    # P16-T02: hazırlanılan TestDaF sürümü ("digital" | "papier"); katalog buna göre filtrelenir.
    exam_format: Mapped[str] = mapped_column(
        String(10), default="digital", server_default="digital"
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    def is_locked(self, now: datetime) -> bool:
        return self.locked_until is not None and self.locked_until > now
