"""Deneme API'si (P02-T05): deneme başlat, cevap gönder, son denemeler."""

import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.attempts.models import Attempt, ItemResponse
from app.attempts.schemas import (
    AttemptCreate,
    AttemptHistory,
    AttemptOut,
    AttemptResult,
    AttemptSubmit,
    AttemptSummary,
    ItemResult,
)
from app.attempts.scoring import score_item, solution_for
from app.auth.deps import get_current_user
from app.auth.models import User
from app.content.models import TaskRow
from app.content.router import get_task_or_404
from app.content.schema import AUTO_SCORED_TYPES, StimulusKind, Task
from app.core.db import get_db
from app.core.errors import AppError

router = APIRouter(prefix="/api/attempts", tags=["attempts"])


def _get_own_attempt(db: Session, attempt_id: uuid.UUID, user: User) -> Attempt:
    attempt = db.get(Attempt, attempt_id)
    # Başkasının denemesi de "yok" sayılır: varlığı sızdırılmaz.
    if attempt is None or attempt.user_id != user.id:
        raise AppError(404, "ATTEMPT_NOT_FOUND", "Dieser Versuch wurde nicht gefunden.")
    return attempt


def grade_attempt(attempt: Attempt, task: Task, responses: dict) -> None:
    """Cevapları puanlar ve denemeyi kapatır (commit çağıran yapar). Sınav oturumu da kullanır."""
    total = 0
    for item in task.items:
        response = responses.get(item.id)
        score = score_item(item, response)
        total += score.points
        attempt.responses.append(
            ItemResponse(
                item_id=item.id,
                response=response,
                is_correct=score.is_correct,
                points=score.points,
                max_points=score.max_points,
                needs_review=score.needs_review,
            )
        )
    attempt.raw_score = total
    attempt.max_score = task.max_score()
    attempt.status = "submitted"
    attempt.submitted_at = datetime.now(UTC)


def _result(attempt: Attempt, task: Task, show_solutions: bool | None = None) -> AttemptResult:
    # Alıştırmada çözüm hemen; sınav oturumunda oturum bitince (show_solutions: after_finish)
    if show_solutions is None:
        show_solutions = attempt.mode == "practice"
    by_id = {r.item_id: r for r in attempt.responses}
    items = []
    for item in task.items:
        r = by_id.get(item.id)
        items.append(
            ItemResult(
                item_id=item.id,
                type=item.type,
                response=r.response if r else None,
                points=r.points if r else 0,
                max_points=item.max_points(),
                is_correct=r.is_correct if r else False,
                needs_review=r.needs_review if r else False,
                auto_scored=item.type in AUTO_SCORED_TYPES,
                solution=solution_for(item) if show_solutions else None,
                explanation=item.explanation if show_solutions else None,
            )
        )
    return AttemptResult(
        id=attempt.id,
        task_id=attempt.task_id,
        mode=attempt.mode,
        status=attempt.status,
        started_at=attempt.started_at,
        submitted_at=attempt.submitted_at,
        raw_score=attempt.raw_score,
        max_score=attempt.max_score,
        items=items,
    )


@router.post("", response_model=AttemptOut, status_code=status.HTTP_201_CREATED)
def create_attempt(
    body: AttemptCreate,
    response: Response,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Attempt:
    task = get_task_or_404(db, body.task_id)
    if body.mode == "exam":
        # Sınav modunda açık deneme varsa o sürdürülür (sayfa yenilendi): dinleme durumu
        # (audio_played_at) korunur, ses baştan çalmaz (P03-T03). Oturumlu sınav: P06.
        open_attempt = db.scalars(
            select(Attempt)
            .where(
                Attempt.user_id == user.id,
                Attempt.task_id == task.id,
                Attempt.mode == "exam",
                Attempt.status == "started",
                Attempt.exam_session_id.is_(None),
            )
            .order_by(Attempt.started_at.desc())
            .limit(1)
        ).first()
        if open_attempt is not None:
            response.status_code = status.HTTP_200_OK
            return open_attempt
    attempt = Attempt(user_id=user.id, task_id=task.id, mode=body.mode, max_score=task.max_score())
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    return attempt


@router.post("/{attempt_id}/audio/{stimulus_id}/played", response_model=AttemptOut)
def mark_audio_played(
    attempt_id: uuid.UUID,
    stimulus_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Attempt:
    """Sesin çalmaya başladığını kaydeder. İlk zaman damgası korunur (idempotent)."""
    attempt = _get_own_attempt(db, attempt_id, user)
    if attempt.status == "submitted":
        raise AppError(409, "ATTEMPT_ALREADY_SUBMITTED", "Dieser Versuch wurde bereits abgegeben.")
    task = get_task_or_404(db, attempt.task_id)
    if not any(s.id == stimulus_id and s.kind == StimulusKind.AUDIO for s in task.stimulus):
        raise AppError(404, "AUDIO_NOT_FOUND", "Diese Audiodatei gehört nicht zur Aufgabe.")
    played = dict(attempt.audio_played_at or {})
    if stimulus_id not in played:
        played[stimulus_id] = datetime.now(UTC).isoformat()
        attempt.audio_played_at = played  # yeni sözlük: JSONB değişikliği algılansın
        db.commit()
        db.refresh(attempt)
    return attempt


@router.post("/{attempt_id}/submit", response_model=AttemptResult)
def submit_attempt(
    attempt_id: uuid.UUID,
    body: AttemptSubmit,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AttemptResult:
    attempt = _get_own_attempt(db, attempt_id, user)
    if attempt.status == "submitted":
        raise AppError(409, "ATTEMPT_ALREADY_SUBMITTED", "Dieser Versuch wurde bereits abgegeben.")
    task = get_task_or_404(db, attempt.task_id)
    grade_attempt(attempt, task, body.responses)
    db.commit()
    db.refresh(attempt)
    return _result(attempt, task)


@router.get("/{attempt_id}", response_model=AttemptResult)
def get_attempt(
    attempt_id: uuid.UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> AttemptResult:
    attempt = _get_own_attempt(db, attempt_id, user)
    if attempt.status != "submitted":
        raise AppError(409, "ATTEMPT_NOT_SUBMITTED", "Dieser Versuch wurde noch nicht abgegeben.")
    return _result(
        attempt, get_task_or_404(db, attempt.task_id), _session_finished(db, attempt) or None
    )


def _session_finished(db: Session, attempt: Attempt) -> bool:
    """Deneme bitmiş bir sınav oturumuna mı ait? (P06-T04: çözümler sınav sonunda açılır)"""
    if attempt.exam_session_id is None:
        return False
    from app.exams.models import ExamSession  # döngüsel içe aktarmayı önler

    s = db.get(ExamSession, attempt.exam_session_id)
    return s is not None and s.status == "finished"


@router.get("", response_model=AttemptHistory)
def list_attempts(
    limit: int = Query(5, ge=1, le=50),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AttemptHistory:
    rows = db.execute(
        select(Attempt, TaskRow)
        .join(TaskRow, TaskRow.id == Attempt.task_id)
        .where(Attempt.user_id == user.id, Attempt.status == "submitted")
        .order_by(Attempt.submitted_at.desc())
        .limit(limit)
    ).all()
    return AttemptHistory(
        items=[
            AttemptSummary(
                id=a.id,
                task_id=a.task_id,
                task_title=t.title,
                task_type=t.task_type,
                skill=t.skill,
                level=t.level,
                raw_score=a.raw_score,
                max_score=a.max_score,
                submitted_at=a.submitted_at,
            )
            for a, t in rows
        ]
    )
