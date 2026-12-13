"""Kart tabloları (P11-T01): decks, cards, card_reviews.

Desteler `content/decks/*.yaml` dosyalarından yüklenir (bkz. app/cards/seed.py). Bu sprintte
yalnızca sistem desteleri var (owner_id boş); öğretmen/öğrenci desteleri P11-T06'da gelir.
"""

import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class Deck(Base):
    __tablename__ = "decks"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    title: Mapped[str] = mapped_column(Text)
    description: Mapped[str | None] = mapped_column(Text)
    level: Mapped[str] = mapped_column(String(2), index=True)
    level_to: Mapped[str | None] = mapped_column(String(2))  # ör. "B2–C1" destesi için C1
    topics: Mapped[list[str]] = mapped_column(ARRAY(Text), default=list)
    # Bölümler: [{"title": "...", "tip_tr": "..."}]; kartlar `section` ile buraya bağlanır.
    sections: Mapped[list[dict]] = mapped_column(JSONB, default=list)
    # Sahip: boş = sistem destesi. visibility: "public" | "private" | "class" (P11-T06).
    owner_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE")
    )
    visibility: Mapped[str] = mapped_column(String(16), default="public")
    position: Mapped[int] = mapped_column(Integer, default=0)
    review_status: Mapped[str] = mapped_column(String(32))
    active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    content_hash: Mapped[str] = mapped_column(String(64))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class Card(Base):
    __tablename__ = "cards"

    id: Mapped[str] = mapped_column(String(80), primary_key=True)
    deck_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("decks.id", ondelete="CASCADE"), index=True
    )
    position: Mapped[int] = mapped_column(Integer)
    section: Mapped[int] = mapped_column(SmallInteger, default=0)
    word: Mapped[str] = mapped_column(Text)
    article: Mapped[str | None] = mapped_column(String(8))
    plural: Mapped[str | None] = mapped_column(Text)
    pos: Mapped[str] = mapped_column(String(32))  # kelime türü: Nomen, Verb, Adjektiv …
    definition: Mapped[str] = mapped_column(Text)  # basit Almanca tanım
    example: Mapped[str | None] = mapped_column(Text)
    translation_tr: Mapped[str | None] = mapped_column(Text)
    audio: Mapped[str | None] = mapped_column(Text)  # P11-T04 (sonra)
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class CardReview(Base):
    """Kullanıcının bir karttaki tekrar durumu (basit Leitner kutusu, P11-T02 vitrini)."""

    __tablename__ = "card_reviews"
    __table_args__ = (UniqueConstraint("user_id", "card_id", name="uq_card_reviews_user_card"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    card_id: Mapped[str] = mapped_column(
        String(80), ForeignKey("cards.id", ondelete="CASCADE"), index=True
    )
    box: Mapped[int] = mapped_column(SmallInteger, default=0)
    due_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    reviews: Mapped[int] = mapped_column(Integer, default=0)
    correct: Mapped[int] = mapped_column(Integer, default=0)
    last_result: Mapped[str | None] = mapped_column(String(16))
    last_reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), index=True)


class CardReviewLog(Base):
    """Her tekrar tek satır: bugünkü tekrar sayısı ve seri (streak) bundan hesaplanır."""

    __tablename__ = "card_review_log"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    card_id: Mapped[str] = mapped_column(String(80), ForeignKey("cards.id", ondelete="CASCADE"))
    result: Mapped[str] = mapped_column(String(16))
    reviewed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
