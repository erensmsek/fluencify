"""Quiz tanımı (P12-T01): öğretmen soru bankasından quiz oluşturur ve önizler."""

import uuid

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth.models import User
from app.classes.deps import require_lehrkraft
from app.core.db import get_db
from app.core.errors import AppError
from app.quiz import questions as qbank
from app.quiz.models import Quiz, QuizRun
from app.quiz.schemas import (
    CandidateQuestion,
    QuizIn,
    QuizOut,
    QuizQuestion,
    QuizRunOut,
    QuizSummary,
)

router = APIRouter(prefix="/api/lehrkraft/quiz", tags=["quiz"])


def get_own_quiz(db: Session, teacher: User, quiz_id: uuid.UUID) -> Quiz:
    quiz = db.get(Quiz, quiz_id)
    if quiz is None:
        raise AppError(404, "QUIZ_NOT_FOUND", "Dieses Quiz gibt es nicht.")
    if quiz.teacher_id != teacher.id:
        raise AppError(403, "FORBIDDEN", "Dafür haben Sie keine Berechtigung.")
    return quiz


def _last_runs(db: Session, quiz_ids: list[uuid.UUID]) -> dict:
    if not quiz_ids:
        return {}
    rows = db.execute(
        select(QuizRun.quiz_id, func.max(QuizRun.finished_at))
        .where(QuizRun.quiz_id.in_(quiz_ids))
        .group_by(QuizRun.quiz_id)
    ).all()
    return dict(rows)


def _summary(q: Quiz, last_run=None) -> QuizSummary:
    return QuizSummary(
        id=q.id,
        title=q.title,
        question_seconds=q.question_seconds,
        question_count=len(q.questions),
        created_at=q.created_at,
        last_run_at=last_run,
    )


RUNS_SHOWN = 5


def _out(db: Session, q: Quiz) -> QuizOut:
    runs = db.scalars(
        select(QuizRun)
        .where(QuizRun.quiz_id == q.id)
        .order_by(QuizRun.finished_at.desc())
        .limit(RUNS_SHOWN)
    ).all()
    return QuizOut(
        **_summary(q, runs[0].finished_at if runs else None).model_dump(),
        questions=[QuizQuestion(**x) for x in q.questions],
        runs=[QuizRunOut.model_validate(r, from_attributes=True) for r in runs],
    )


@router.get("/fragen", response_model=list[CandidateQuestion])
def candidate_questions(
    skill: str | None = Query(default=None, max_length=16),
    level: str | None = Query(default=None, max_length=2),
    user: User = Depends(require_lehrkraft),
    db: Session = Depends(get_db),
) -> list[CandidateQuestion]:
    """Quiz'e eklenebilecek sorular (seçmeli sorular ve boşluk doldurmanın her boşluğu)."""
    return [
        CandidateQuestion(**q, task_title=row.title, skill=row.skill, level=row.level)
        for row, q in qbank.candidate_questions(db, skill=skill, level=level)
    ]


@router.get("", response_model=list[QuizSummary])
def list_quizzes(
    user: User = Depends(require_lehrkraft), db: Session = Depends(get_db)
) -> list[QuizSummary]:
    quizzes = db.scalars(
        select(Quiz).where(Quiz.teacher_id == user.id).order_by(Quiz.created_at.desc())
    ).all()
    last = _last_runs(db, [q.id for q in quizzes])
    return [_summary(q, last.get(q.id)) for q in quizzes]


@router.post("", response_model=QuizOut, status_code=status.HTTP_201_CREATED)
def create_quiz(
    body: QuizIn, user: User = Depends(require_lehrkraft), db: Session = Depends(get_db)
) -> QuizOut:
    try:
        questions = qbank.resolve(db, body.question_keys)
    except KeyError as e:
        raise AppError(422, "QUESTION_NOT_FOUND", f"Frage nicht gefunden: {e.args[0]}") from e
    quiz = Quiz(
        teacher_id=user.id,
        title=body.title,
        question_seconds=body.question_seconds,
        questions=questions,
    )
    db.add(quiz)
    db.commit()
    db.refresh(quiz)
    return _out(db, quiz)


@router.get("/{quiz_id}", response_model=QuizOut)
def get_quiz(
    quiz_id: uuid.UUID, user: User = Depends(require_lehrkraft), db: Session = Depends(get_db)
) -> QuizOut:
    """Önizleme: sorular ve doğru cevaplar (yalnızca quiz'in sahibi)."""
    return _out(db, get_own_quiz(db, user, quiz_id))


@router.delete("/{quiz_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_quiz(
    quiz_id: uuid.UUID, user: User = Depends(require_lehrkraft), db: Session = Depends(get_db)
) -> Response:
    db.delete(get_own_quiz(db, user, quiz_id))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
