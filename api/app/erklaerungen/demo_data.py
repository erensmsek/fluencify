"""Konu anlatımları demo verisi (P24-T02, A6).

`seed_demo(db, users)`: "fortgeschritten" (Deniz) üç anlatımı okumuş, ikisinde mini kontrolü
çözmüş olur; listede "Kontrolle: 4/4" ve "Gelesen" görünür. "lernende" (Lena) boş kalır.
Var olmayan anlatım kimlikleri atlanır (içerik değişirse demo bozulmaz).
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.auth.models import User
from app.erklaerungen.content import get_one
from app.erklaerungen.models import ErklaerungView

# (anlatım, kaç gün önce, okuma sayısı, mini kontrolde doğru sayısı – None: çözülmedi)
DENIZ_VIEWS: tuple[tuple[str, int, int, int | None], ...] = (
    ("konnektoren", 12, 3, 4),
    ("passiv", 6, 2, 3),
    ("grafik-beschreiben", 2, 1, None),
)


def seed_demo(db: Session, users: dict[str, User], now: datetime | None = None) -> dict:
    user = users.get("fortgeschritten")
    if user is None:
        return {"erklaerung_views": 0}
    now = now or datetime.now(UTC)
    count = 0
    for erklaerung_id, days_ago, views, correct in DENIZ_VIEWS:
        doc = get_one(erklaerung_id)
        if doc is None:
            continue
        seen = now - timedelta(days=days_ago)
        db.add(
            ErklaerungView(
                user_id=user.id,
                erklaerung_id=doc.id,
                view_count=views,
                first_viewed_at=seen,
                last_viewed_at=seen + timedelta(minutes=10),
                check_correct=correct,
                check_total=len(doc.check) if correct is not None else None,
                checked_at=seen + timedelta(minutes=8) if correct is not None else None,
            )
        )
        count += 1
    db.commit()
    return {"erklaerung_views": count}
