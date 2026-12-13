"""Karteikarten-API (P11-T01/T02 vitrini).

GET  /api/cards/decks                 desteler + kullanıcının sayıları
GET  /api/cards/decks/{id}            deste, bölümler, kartlar (+ kullanıcı durumu)
GET  /api/cards/decks/{id}/session    tekrar sırası: önce vadesi gelenler, sonra yeni kartlar
POST /api/cards/{card_id}/review      "gewusst" | "nochmal"
GET  /api/cards/summary               Heute/panel özeti
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth.deps import get_current_user
from app.auth.models import User
from app.cards.models import Card, CardReview, CardReviewLog, Deck
from app.cards.schemas import (
    CardOut,
    DeckDetail,
    DeckOut,
    DeckStats,
    ReviewIn,
    ReviewOut,
    SectionOut,
    SummaryOut,
)
from app.cards.srs import LEARNED_BOX, Result, next_state, streak
from app.core.db import get_db
from app.core.errors import AppError

router = APIRouter(prefix="/api/cards", tags=["karteikarten"])


def _now() -> datetime:
    return datetime.now(UTC)


def _not_found() -> AppError:
    return AppError(404, "DECK_NOT_FOUND", "Dieser Kartenstapel wurde nicht gefunden.")


def _visible_decks(db: Session) -> list[Deck]:
    return list(
        db.scalars(
            select(Deck)
            .where(Deck.active.is_(True), Deck.visibility == "public")
            .order_by(Deck.position, Deck.level, Deck.title)
        )
    )


def _stats(db: Session, user: User, now: datetime) -> dict[str, DeckStats]:
    """Deste başına toplam/yeni/vadesi gelen/öğrenilmiş kart sayısı (tek sorgu)."""
    rows = db.execute(
        select(
            Card.deck_id,
            func.count(Card.id),
            func.count(CardReview.id),
            func.count(CardReview.id).filter(CardReview.due_at <= now),
            func.count(CardReview.id).filter(CardReview.box >= LEARNED_BOX),
        )
        .outerjoin(CardReview, (CardReview.card_id == Card.id) & (CardReview.user_id == user.id))
        .where(Card.active.is_(True))
        .group_by(Card.deck_id)
    ).all()
    return {
        deck_id: DeckStats(total=total, new=total - seen, due=due, learned=learned)
        for deck_id, total, seen, due, learned in rows
    }


def _deck_out(deck: Deck, stats: DeckStats | None) -> DeckOut:
    return DeckOut(
        id=deck.id,
        title=deck.title,
        description=deck.description,
        level=deck.level,
        level_to=deck.level_to,
        topics=deck.topics or [],
        stats=stats or DeckStats(total=0, new=0, due=0, learned=0),
    )


def _card_out(card: Card, review: CardReview | None) -> CardOut:
    return CardOut(
        id=card.id,
        position=card.position,
        section=card.section,
        word=card.word,
        article=card.article,
        plural=card.plural,
        pos=card.pos,
        definition=card.definition,
        example=card.example,
        translation_tr=card.translation_tr,
        box=review.box if review else None,
        due_at=review.due_at if review else None,
    )


def _get_deck(db: Session, deck_id: str) -> Deck:
    deck = db.get(Deck, deck_id)
    if deck is None or not deck.active or deck.visibility != "public":
        raise _not_found()
    return deck


def _cards_with_reviews(db: Session, user: User, deck_id: str) -> list[tuple[Card, CardReview]]:
    return list(
        db.execute(
            select(Card, CardReview)
            .outerjoin(
                CardReview, (CardReview.card_id == Card.id) & (CardReview.user_id == user.id)
            )
            .where(Card.deck_id == deck_id, Card.active.is_(True))
            .order_by(Card.position)
        ).all()
    )


@router.get("/decks", response_model=list[DeckOut])
def list_decks(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    stats = _stats(db, user, _now())
    return [_deck_out(d, stats.get(d.id)) for d in _visible_decks(db)]


@router.get("/decks/{deck_id}", response_model=DeckDetail)
def get_deck(deck_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    deck = _get_deck(db, deck_id)
    stats = _stats(db, user, _now()).get(deck.id)
    base = _deck_out(deck, stats)
    return DeckDetail(
        **base.model_dump(),
        sections=[SectionOut(title=s["title"], tip_tr=s.get("tip_tr")) for s in deck.sections],
        cards=[_card_out(c, r) for c, r in _cards_with_reviews(db, user, deck.id)],
    )


@router.get("/decks/{deck_id}/session", response_model=list[CardOut])
def review_session(
    deck_id: str,
    limit: int = Query(20, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Tekrar sırası: önce vadesi gelenler (en eski önce), sonra yeni kartlar (deste sırasıyla)."""
    deck = _get_deck(db, deck_id)
    now = _now()
    rows = _cards_with_reviews(db, user, deck.id)
    due = sorted(
        ((c, r) for c, r in rows if r is not None and r.due_at <= now), key=lambda x: x[1].due_at
    )
    new = [(c, r) for c, r in rows if r is None]
    return [_card_out(c, r) for c, r in (due + new)[:limit]]


@router.post("/{card_id}/review", response_model=ReviewOut)
def review_card(
    card_id: str,
    body: ReviewIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    card = db.get(Card, card_id)
    if card is None or not card.active:
        raise AppError(404, "CARD_NOT_FOUND", "Diese Karte wurde nicht gefunden.")
    deck = _get_deck(db, card.deck_id)
    now = _now()
    review = db.scalar(
        select(CardReview).where(CardReview.user_id == user.id, CardReview.card_id == card.id)
    )
    if review is None:
        review = CardReview(user_id=user.id, card_id=card.id, box=0, reviews=0, correct=0)
        db.add(review)
    result = Result(body.result)
    review.box, review.due_at = next_state(review.box or 0, result, now)
    review.reviews = (review.reviews or 0) + 1
    if result == Result.GEWUSST:
        review.correct = (review.correct or 0) + 1
    review.last_result = result.value
    review.last_reviewed_at = now
    db.add(CardReviewLog(user_id=user.id, card_id=card.id, result=result.value, reviewed_at=now))
    db.commit()
    stats = _stats(db, user, now).get(deck.id) or DeckStats(total=0, new=0, due=0, learned=0)
    return ReviewOut(
        card_id=card.id,
        box=review.box,
        due_at=review.due_at,
        learned=review.box >= LEARNED_BOX,
        deck_stats=stats,
    )


@router.get("/summary", response_model=SummaryOut)
def summary(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    now = _now()
    stats = _stats(db, user, now)
    decks = _visible_decks(db)
    visible = [stats[d.id] for d in decks if d.id in stats]
    day_rows = db.scalars(
        select(func.date(func.timezone("UTC", CardReviewLog.reviewed_at)))
        .where(
            CardReviewLog.user_id == user.id,
            CardReviewLog.reviewed_at >= now - timedelta(days=90),
        )
        .distinct()
    ).all()
    today = now.date()
    reviewed_today = db.scalar(
        select(func.count(CardReviewLog.id)).where(
            CardReviewLog.user_id == user.id,
            CardReviewLog.reviewed_at >= datetime(today.year, today.month, today.day, tzinfo=UTC),
        )
    )
    return SummaryOut(
        due_total=sum(s.due for s in visible),
        new_total=sum(s.new for s in visible),
        learned_total=sum(s.learned for s in visible),
        reviewed_today=reviewed_today or 0,
        streak_days=streak(set(day_rows), today),
        suggested_deck=_suggest(decks, stats),
    )


def _suggest(decks: list[Deck], stats: dict[str, DeckStats]) -> DeckOut | None:
    if not decks:
        return None
    with_due = [d for d in decks if stats.get(d.id) and stats[d.id].due > 0]
    if with_due:
        best = max(with_due, key=lambda d: stats[d.id].due)
        return _deck_out(best, stats[best.id])
    started = [d for d in decks if (s := stats.get(d.id)) and 0 < s.new < s.total]
    pick = (
        started[0]
        if started
        else next((d for d in decks if (s := stats.get(d.id)) and s.new > 0), decks[0])
    )
    return _deck_out(pick, stats.get(pick.id))
