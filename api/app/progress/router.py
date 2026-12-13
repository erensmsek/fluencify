"""İlerleme özeti (P06-T05): `GET /api/progress/summary`.

Veri kaynakları:
- Lesen/Hören (ve otomatik puanlanan diğerleri): gönderilmiş denemeler (`attempts.raw_score/max_score`).
- Schreiben/Sprechen: biten gönderimlerin KI puanı (`feedback.score`, 0–5) ve hata işaretleri.
  Puansız gönderimler (ör. SPR-1) yalnızca çalışma süresine sayılır.
- Simülasyon geçmişi: biten sınav oturumları (tahmin P06-T04 `score_estimate` ile).
"""

from __future__ import annotations

from collections import Counter
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.attempts.models import Attempt
from app.auth.deps import get_current_user
from app.auth.models import User
from app.content.models import ExamSetRow, TaskRow
from app.core.db import get_db
from app.exams.models import ExamSession
from app.exams.score_estimate import estimate
from app.progress.schemas import ErrorCategoryStat, ProgressSummary, SimulationEntry
from app.progress.summary import (
    KI_SKILLS,
    Point,
    attempt_seconds,
    daily_series,
    skill_summaries,
    task_type_stats,
)
from app.submissions.models import STATUS_DONE, ErrorAnnotation, Feedback, Submission

router = APIRouter(prefix="/api/progress", tags=["progress"])

TOP_ERRORS = 3
SIMULATION_LIMIT = 20


def _now() -> datetime:
    return datetime.now(UTC)


@router.get("/summary", response_model=ProgressSummary)
def summary(
    days: int = Query(30, ge=7, le=365),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProgressSummary:
    since = _now() - timedelta(days=days)
    points = _attempt_points(db, user, since) + _submission_points(db, user, since)
    stats, weak = task_type_stats(points)
    total, window = _study_seconds(db, user, since)
    return ProgressSummary(
        days=days,
        since=since,
        skills=skill_summaries(points),
        series=daily_series(points),
        task_types=stats,
        weak_task_types=weak,
        error_categories=_error_categories(db, user, since),
        simulations=_simulations(db, user),
        study_seconds_total=total,
        study_seconds_window=window,
    )


def _attempt_points(db: Session, user: User, since: datetime) -> list[Point]:
    rows = db.execute(
        select(
            TaskRow.skill,
            TaskRow.task_type,
            Attempt.submitted_at,
            Attempt.raw_score,
            Attempt.max_score,
        )
        .join(TaskRow, TaskRow.id == Attempt.task_id)
        .where(
            Attempt.user_id == user.id,
            Attempt.status == "submitted",
            Attempt.submitted_at >= since,
            Attempt.max_score > 0,
            TaskRow.skill.not_in(KI_SKILLS),
        )
    ).all()
    return [Point(skill, tt, at, min(1.0, (raw or 0) / mx)) for skill, tt, at, raw, mx in rows]


def _submission_points(db: Session, user: User, since: datetime) -> list[Point]:
    rows = db.execute(
        select(TaskRow.skill, TaskRow.task_type, Submission.finished_at, Feedback.score)
        .join(Feedback, Feedback.submission_id == Submission.id)
        .join(Attempt, Attempt.id == Submission.attempt_id)
        .join(TaskRow, TaskRow.id == Attempt.task_id)
        .where(
            Attempt.user_id == user.id,
            Submission.status == STATUS_DONE,
            Submission.finished_at >= since,
            Feedback.score.is_not(None),
        )
    ).all()
    return [
        Point(skill, tt, at, max(0.0, min(5.0, score)) / 5, float(score))
        for skill, tt, at, score in rows
    ]


def _error_categories(db: Session, user: User, since: datetime) -> list[ErrorCategoryStat]:
    rows = db.execute(
        select(Submission.kind, ErrorAnnotation.category, func.count())
        .join(Feedback, Feedback.id == ErrorAnnotation.feedback_id)
        .join(Submission, Submission.id == Feedback.submission_id)
        .join(Attempt, Attempt.id == Submission.attempt_id)
        .where(Attempt.user_id == user.id, Submission.finished_at >= since)
        .group_by(Submission.kind, ErrorAnnotation.category)
    ).all()
    skill_of = {"writing": "schreiben", "speaking": "sprechen"}
    out: list[ErrorCategoryStat] = []
    for kind in ("writing", "speaking"):
        counts = Counter({cat: n for k, cat, n in rows if k == kind})
        # eşitlikte alfabetik: yanıt kararlı olsun
        top = sorted(counts.items(), key=lambda x: (-x[1], x[0]))[:TOP_ERRORS]
        out += [ErrorCategoryStat(skill=skill_of[kind], category=c, count=n) for c, n in top]
    return out


def _simulations(db: Session, user: User) -> list[SimulationEntry]:
    rows = db.execute(
        select(ExamSession, ExamSetRow)
        .join(ExamSetRow, ExamSetRow.id == ExamSession.exam_set_id)
        .where(ExamSession.user_id == user.id, ExamSession.status == "finished")
        .order_by(ExamSession.finished_at.desc())
        .limit(SIMULATION_LIMIT)
    ).all()
    out = []
    for s, es in rows:
        raw, mx = s.raw_score or 0, s.max_score or 0
        est = estimate(es.content.get("score_estimate", "linear_v1"), raw, mx)
        out.append(
            SimulationEntry(
                id=s.id,
                exam_set_id=s.exam_set_id,
                title=es.title,
                section=es.section,
                finished_at=s.finished_at,
                raw_score=raw,
                max_score=mx,
                scaled=est.scaled,
                tdn=est.tdn,
            )
        )
    return out


def _study_seconds(db: Session, user: User, since: datetime) -> tuple[int, int]:
    """Deneme başına başlangıç → (gönderim ya da son gönderim) süresi, deneme başına üst sınırlı."""
    last_sub = (
        select(Submission.attempt_id, func.max(Submission.created_at).label("at"))
        .group_by(Submission.attempt_id)
        .subquery()
    )
    rows = db.execute(
        select(Attempt.started_at, func.coalesce(Attempt.submitted_at, last_sub.c.at))
        .outerjoin(last_sub, last_sub.c.attempt_id == Attempt.id)
        .where(Attempt.user_id == user.id)
    ).all()
    total = window = 0
    for start, end in rows:
        sec = attempt_seconds(start, end)
        total += sec
        if end is not None and end >= since:
            window += sec
    return total, window
