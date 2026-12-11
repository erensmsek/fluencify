"""Katalog API'si (P02-T04): görev listesi, görev ayrıntısı, strateji kartı."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy import any_, func, or_, select
from sqlalchemy.dialects.postgresql import distinct_on
from sqlalchemy.orm import Session

from app.attempts.models import Attempt
from app.auth.deps import get_current_user
from app.auth.models import User
from app.content.models import StrategyCardRow, TaskRow
from app.content.public import (
    LastAttempt,
    StrategyCardOut,
    TaskList,
    TaskPublic,
    TaskSummary,
    TranscriptList,
    TranscriptOut,
    public_task,
)
from app.content.schema import ExamFormat, Level, Skill, Task
from app.content.task_type_rules import task_type_name
from app.core.db import get_db
from app.core.errors import AppError

router = APIRouter(prefix="/api", tags=["content"])


def get_task_or_404(db: Session, task_id: str) -> Task:
    row = db.get(TaskRow, task_id)
    if row is None or not row.active:
        raise AppError(404, "TASK_NOT_FOUND", "Diese Aufgabe gibt es nicht.")
    return Task.model_validate(row.content)


def _last_attempts(db: Session, user_id, task_ids: list[str]) -> dict[str, LastAttempt]:
    if not task_ids:
        return {}
    rows = db.execute(
        select(Attempt.task_id, Attempt.raw_score, Attempt.max_score, Attempt.submitted_at)
        .where(
            Attempt.user_id == user_id,
            Attempt.task_id.in_(task_ids),
            Attempt.status == "submitted",
        )
        .order_by(Attempt.task_id, Attempt.submitted_at.desc())
        .ext(distinct_on(Attempt.task_id))
    ).all()
    return {
        r.task_id: LastAttempt(
            raw_score=r.raw_score, max_score=r.max_score, submitted_at=r.submitted_at
        )
        for r in rows
    }


@router.get("/tasks", response_model=TaskList)
def list_tasks(
    skill: Skill | None = None,
    level: Level | None = None,
    task_type: str | None = None,
    topic: str | None = None,
    exam_format: ExamFormat | None = Query(
        None, description="Sürüm filtresi. Sürümden bağımsız (GEN-*) görevler de döner."
    ),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TaskList:
    query = select(TaskRow).where(TaskRow.active.is_(True))
    if skill:
        query = query.where(TaskRow.skill == skill.value)
    if level:
        query = query.where(TaskRow.level == level.value)
    if task_type:
        query = query.where(TaskRow.task_type == task_type)
    if topic:
        query = query.where(any_(TaskRow.topics) == topic)
    if exam_format:
        query = query.where(
            or_(TaskRow.exam_format == exam_format.value, TaskRow.exam_format.is_(None))
        )

    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    rows = db.scalars(
        query.order_by(TaskRow.skill, TaskRow.task_type, TaskRow.level, TaskRow.id)
        .limit(limit)
        .offset(offset)
    ).all()
    last = _last_attempts(db, user.id, [r.id for r in rows])

    items = []
    for r in rows:
        task = Task.model_validate(r.content)
        items.append(
            TaskSummary(
                id=r.id,
                task_type=r.task_type,
                task_type_name=task_type_name(r.task_type),
                exam_format=r.exam_format,
                skill=r.skill,
                level=r.level,
                topics=r.topics,
                title=r.title,
                work_seconds=task.timing.work_seconds,
                max_score=task.max_score(),
                is_example=r.is_example,
                last_attempt=last.get(r.id),
            )
        )
    return TaskList(items=items, total=total, limit=limit, offset=offset)


@router.get("/tasks/{task_id}", response_model=TaskPublic)
def get_task(
    task_id: str, _: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> TaskPublic:
    return public_task(get_task_or_404(db, task_id))


@router.get("/tasks/{task_id}/transcripts", response_model=TranscriptList)
def get_transcripts(
    task_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> TranscriptList:
    """Ses/video transkriptleri (alıştırma modunda dinledikten sonra, P03-T03/T04).

    Görev ayrıntısında gönderilmez, çünkü Hören cevaplarını ele verir. Kullanıcının bu
    görevde açık bir sınav modu denemesi varsa kilitlidir.
    """
    task = get_task_or_404(db, task_id)
    open_exam = db.scalar(
        select(func.count())
        .select_from(Attempt)
        .where(
            Attempt.user_id == user.id,
            Attempt.task_id == task.id,
            Attempt.mode == "exam",
            Attempt.status == "started",
        )
    )
    if open_exam:
        raise AppError(
            403,
            "TRANSCRIPT_LOCKED",
            "Das Transkript ist erst nach der Abgabe der Prüfung verfügbar.",
        )
    return TranscriptList(
        items=[
            TranscriptOut(stimulus_id=s.id, kind=s.kind.value, transcript=s.transcript)
            for s in task.stimulus
            if s.transcript
        ]
    )


@router.get("/strategies/{task_type}", response_model=StrategyCardOut)
def get_strategy(
    task_type: str, _: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> StrategyCardOut:
    row = db.get(StrategyCardRow, task_type)
    if row is None or not row.active:
        raise AppError(
            404, "STRATEGY_NOT_FOUND", "Für diesen Aufgabentyp gibt es noch keine Strategie."
        )
    return StrategyCardOut(**row.content)
