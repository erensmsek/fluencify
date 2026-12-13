"""Konu anlatımları API'si (P22-T03, P22-T06 vitrin).

GET  /api/erklaerungen               liste (seviye, kategori, arama), okundu bilgisiyle
GET  /api/erklaerungen/{id}          anlatım + mini kontrol soruları (cevapsız); okundu kaydı
POST /api/erklaerungen/{id}/check    mini kontrolü değerlendirir, son sonucu kaydeder
"""

from datetime import UTC, datetime

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.deps import get_current_user
from app.auth.models import User
from app.core.db import get_db
from app.core.errors import AppError
from app.erklaerungen.content import CATEGORIES, LEVELS, Erklaerung, get_all, get_one, public_doc
from app.erklaerungen.models import ErklaerungView

router = APIRouter(prefix="/api/erklaerungen", tags=["erklaerungen"])


class ListItem(BaseModel):
    id: str
    title: str
    level: str
    category: str
    summary: str
    topics: list[str]
    viewed: bool
    check_correct: int | None
    check_total: int | None


class CheckAnswer(BaseModel):
    item_id: str = Field(min_length=1, max_length=64)
    option_id: str = Field(min_length=1, max_length=16)


class CheckIn(BaseModel):
    answers: list[CheckAnswer] = Field(min_length=1, max_length=10)


class CheckResult(BaseModel):
    item_id: str
    correct: bool
    answer: str
    explanation: str
    block: int | None


class CheckOut(BaseModel):
    correct: int
    total: int
    results: list[CheckResult]


def _doc_or_404(erklaerung_id: str) -> Erklaerung:
    doc = get_one(erklaerung_id)
    if doc is None:
        raise AppError(404, "ERKLAERUNG_NOT_FOUND", "Diese Erklärung wurde nicht gefunden.")
    return doc


def _view(db: Session, user: User, erklaerung_id: str) -> ErklaerungView | None:
    return db.scalar(
        select(ErklaerungView).where(
            ErklaerungView.user_id == user.id, ErklaerungView.erklaerung_id == erklaerung_id
        )
    )


@router.get("", response_model=list[ListItem])
def list_erklaerungen(
    level: str | None = Query(default=None),
    category: str | None = Query(default=None),
    q: str | None = Query(default=None, max_length=100),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ListItem]:
    if level and level not in LEVELS:
        raise AppError(422, "INVALID_LEVEL", "Dieses Niveau gibt es nicht.")
    if category and category not in CATEGORIES:
        raise AppError(422, "INVALID_CATEGORY", "Diese Kategorie gibt es nicht.")
    needle = (q or "").strip().casefold()
    docs = [
        d
        for d in get_all()
        if (not level or d.level == level)
        and (not category or d.category == category)
        and (not needle or needle in d.search_text())
    ]
    views = {
        v.erklaerung_id: v
        for v in db.scalars(select(ErklaerungView).where(ErklaerungView.user_id == user.id))
    }
    return [
        ListItem(
            id=d.id,
            title=d.title,
            level=d.level,
            category=d.category,
            summary=d.summary,
            topics=d.topics,
            viewed=d.id in views,
            check_correct=views[d.id].check_correct if d.id in views else None,
            check_total=views[d.id].check_total if d.id in views else None,
        )
        for d in docs
    ]


@router.get("/{erklaerung_id}")
def get_erklaerung(
    erklaerung_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    doc = _doc_or_404(erklaerung_id)
    view = _view(db, user, doc.id)
    if view is None:
        view = ErklaerungView(user_id=user.id, erklaerung_id=doc.id, view_count=1)
        db.add(view)
    else:
        view.view_count += 1
        view.last_viewed_at = datetime.now(UTC)
    db.commit()
    data = public_doc(doc)
    data["last_check"] = (
        {"correct": view.check_correct, "total": view.check_total}
        if view.check_total is not None
        else None
    )
    return data


@router.post("/{erklaerung_id}/check", response_model=CheckOut)
def check_erklaerung(
    erklaerung_id: str,
    payload: CheckIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CheckOut:
    doc = _doc_or_404(erklaerung_id)
    given = {a.item_id: a.option_id for a in payload.answers}
    unknown = [i for i in given if doc.check_item(i) is None]
    if unknown:
        raise AppError(422, "UNKNOWN_ITEM", "Diese Frage gehört nicht zu dieser Erklärung.")
    if len(given) != len(doc.check):
        raise AppError(422, "INCOMPLETE_CHECK", "Bitte beantworten Sie alle Fragen.")

    results = [
        CheckResult(
            item_id=c.id,
            correct=given[c.id] == c.answer,
            answer=c.answer,
            explanation=c.explanation,
            block=c.block,
        )
        for c in doc.check
    ]
    correct = sum(r.correct for r in results)

    view = _view(db, user, doc.id)
    if view is None:
        view = ErklaerungView(user_id=user.id, erklaerung_id=doc.id, view_count=1)
        db.add(view)
    view.check_correct = correct
    view.check_total = len(results)
    view.checked_at = datetime.now(UTC)
    db.commit()
    return CheckOut(correct=correct, total=len(results), results=results)
