"""Yapay zekâ yanıt önbelleği: `ai_cache` tablosu (03 §4, 04 §2).

İki anahtar tutulur:
- `key`: girdi + sağlayıcı + model. Normal modda aynı girdi aynı modele tekrar sorulmaz.
- `input_hash`: yalnızca girdi. `DEMO_MODE=true` iken modelden bağımsız olarak
  önceden ısıtılmış bir yanıt varsa o kullanılır.

Öğrenci metni yalnızca hash olarak anahtara girer; tabloda metnin kendisi tutulmaz.
"""

from datetime import datetime
from typing import Protocol

from sqlalchemy import DateTime, String, func, select
from sqlalchemy.dialects.postgresql import JSONB, insert
from sqlalchemy.orm import Mapped, Session, mapped_column, sessionmaker

from app.core.db import Base


class AiCacheRow(Base):
    __tablename__ = "ai_cache"

    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    input_hash: Mapped[str] = mapped_column(String(64), index=True)
    task_kind: Mapped[str] = mapped_column(String(32))
    provider: Mapped[str] = mapped_column(String(32))
    model: Mapped[str] = mapped_column(String(128))
    response: Mapped[dict] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class CacheEntry(Protocol):
    provider: str
    model: str
    response: dict


class LLMCache(Protocol):
    """Gateway'in kullandığı önbellek arayüzü (testlerde bellek içi sürüm kullanılır)."""

    def get(self, key: str) -> CacheEntry | None: ...

    def get_by_input(self, input_hash: str) -> CacheEntry | None: ...

    def put(
        self,
        *,
        key: str,
        input_hash: str,
        task_kind: str,
        provider: str,
        model: str,
        response: dict,
    ) -> None: ...


class DbCache:
    """`ai_cache` tablosunu kullanan önbellek. Her işlem kendi kısa oturumunu açar."""

    def __init__(self, session_factory: sessionmaker[Session] | None = None) -> None:
        if session_factory is None:
            from app.core.db import SessionLocal

            session_factory = SessionLocal
        self._session_factory = session_factory

    def get(self, key: str) -> AiCacheRow | None:
        with self._session_factory() as db:
            return db.get(AiCacheRow, key)

    def get_by_input(self, input_hash: str) -> AiCacheRow | None:
        with self._session_factory() as db:
            stmt = (
                select(AiCacheRow)
                .where(AiCacheRow.input_hash == input_hash)
                .order_by(AiCacheRow.created_at.desc())
                .limit(1)
            )
            return db.scalars(stmt).first()

    def put(
        self,
        *,
        key: str,
        input_hash: str,
        task_kind: str,
        provider: str,
        model: str,
        response: dict,
    ) -> None:
        values = {
            "key": key,
            "input_hash": input_hash,
            "task_kind": task_kind,
            "provider": provider,
            "model": model,
            "response": response,
        }
        stmt = insert(AiCacheRow).values(**values)
        stmt = stmt.on_conflict_do_update(
            index_elements=[AiCacheRow.key],
            set_={"response": stmt.excluded.response, "created_at": func.now()},
        )
        with self._session_factory() as db:
            db.execute(stmt)
            db.commit()
