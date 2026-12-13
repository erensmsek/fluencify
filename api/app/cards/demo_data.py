"""Karteikarten demo verisi (P24-T02, akış A5).

`app.demo.reset` bu modülü kendisi bulur ve `seed_demo(db, users)` çağırır (app/demo/seed.py).
- Desteler önce `content/decks/`'ten yüklenir (sıfırlama desteleri ayrıca yüklemez).
- "Deniz" (dolu hesap): son iki haftada gerçekçi tekrar geçmişi. Dünden geriye 5 günlük seri,
  bugün henüz tekrar yok → panelde "Heute für Sie: Karteikarten wiederholen (N fällig)".
- "Lena" (boş hesap): kart verisi yok, panel "Neue Wörter lernen" önerir.

Sabit tohum: her sıfırlamada aynı veri. Zaman `users.now`'dan hesaplanır.
"""

from __future__ import annotations

import random
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.cards.models import Card, CardReview, CardReviewLog
from app.cards.seed import sync_decks
from app.cards.srs import Result, next_state

SEED = 1105
# (gün önce, saat): 13–8 gün önce ara ara, son 5 gün (5..1) art arda; bugün yok.
STUDY_DAYS = [(13, 19), (11, 20), (9, 18), (8, 21), (5, 19), (4, 20), (3, 18), (2, 21), (1, 19)]
# Deniz'in çalıştığı desteler, sırayla: yeni kartlar bu sırayla açılır.
DENIZ_DECKS = ["a1-wohnen", "b2-hochschule-studium", "b1-arbeit-beruf"]
NEW_PER_DAY = 9
P_KNOWN = 0.78


def simulate(
    db: Session, user_id, deck_ids: list[str], now: datetime, rng: random.Random
) -> dict[str, int]:
    """Gün gün tekrar oturumlarını taklit eder ve CardReview/CardReviewLog satırlarını yazar."""
    cards = list(
        db.scalars(
            select(Card)
            .where(Card.deck_id.in_(deck_ids), Card.active.is_(True))
            .order_by(Card.deck_id, Card.position)
        )
    )
    order = {d: i for i, d in enumerate(deck_ids)}
    fresh = sorted(cards, key=lambda c: (order[c.deck_id], c.position))
    state: dict[str, CardReview] = {}
    logs = 0
    for days_ago, hour in STUDY_DAYS:
        at = (now - timedelta(days=days_ago)).replace(hour=hour, minute=0, second=0, microsecond=0)
        due = [r for r in state.values() if r.due_at <= at]
        new = fresh[:NEW_PER_DAY]
        fresh = fresh[NEW_PER_DAY:]
        for card_id, review in [(r.card_id, r) for r in due] + [(c.id, None) for c in new]:
            if review is None:
                review = CardReview(user_id=user_id, card_id=card_id, box=0, reviews=0, correct=0)
                state[card_id] = review
            # Bilmeme olasılığı yüksek kutularda azalır
            known = rng.random() < min(0.95, P_KNOWN + 0.04 * review.box)
            result = Result.GEWUSST if known else Result.NOCHMAL
            review.box, review.due_at = next_state(review.box, result, at)
            review.reviews += 1
            review.correct += int(known)
            review.last_result = result.value
            review.last_reviewed_at = at
            db.add(
                CardReviewLog(user_id=user_id, card_id=card_id, result=result.value, reviewed_at=at)
            )
            logs += 1
            if not known:  # aynı oturumda bir kez daha → bilindi
                at = at + timedelta(minutes=1)
                review.box, review.due_at = next_state(review.box, Result.GEWUSST, at)
                review.reviews += 1
                review.correct += 1
                review.last_result = Result.GEWUSST.value
                review.last_reviewed_at = at
                db.add(
                    CardReviewLog(
                        user_id=user_id,
                        card_id=card_id,
                        result=Result.GEWUSST.value,
                        reviewed_at=at,
                    )
                )
                logs += 1
    db.add_all(state.values())
    db.flush()
    due_now = sum(1 for r in state.values() if r.due_at <= now)
    return {"karten": len(state), "wiederholungen": logs, "faellig_heute": due_now}


def seed_demo(db: Session, users: Any) -> dict:
    """users: app.demo.seed.DemoUsers (lernende, fortgeschritten, lehrkraft, now)."""
    decks = sync_decks(db)
    now = getattr(users, "now", None) or datetime.now(UTC)
    rng = random.Random(SEED)
    available = set(db.scalars(select(Card.deck_id).distinct()))
    deck_ids = [d for d in DENIZ_DECKS if d in available]
    deniz = simulate(db, users.fortgeschritten.id, deck_ids, now, rng) if deck_ids else {}
    return {"decks": decks["created"] + decks["updated"] + decks["unchanged"], "deniz": deniz}
