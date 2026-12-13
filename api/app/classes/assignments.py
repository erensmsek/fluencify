"""Ödevler (P08-T03): oluşturma, öğrenci durumu, denemelerin ödeve bağlanması.

Denemeler `attempts` modülünde, ödevden habersiz oluşturulur. Bir ödevi tamamlayan deneme şöyle
bulunur ve `attempts.assignment_id` ile bağlanır (ilk bulunduğunda, bir kez):

- Görev ödevi: öğrencinin o görevde, ödevin başlangıcından sonra teslim ettiği ilk deneme
  (ödev sınav modundaysa yalnızca sınav modundaki denemeler sayılır).
- Sınav seti ödevi: öğrencinin o sette, başlangıçtan sonra bitirdiği ilk sınav oturumu
  (oturumun denemeleri ödeve bağlanır).

Durum: `offen` · `ueberfaellig` (son tarih geçti, teslim yok) · `erledigt` · `verspaetet`
(son tarihten sonra teslim edildi).
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.attempts.models import Attempt
from app.classes.models import Assignment, ClassMember, SchoolClass
from app.content.models import ExamSetRow, TaskRow
from app.core.errors import AppError
from app.exams.models import ExamSession

STATUS_OFFEN = "offen"
STATUS_UEBERFAELLIG = "ueberfaellig"
STATUS_ERLEDIGT = "erledigt"
STATUS_VERSPAETET = "verspaetet"


@dataclass
class Completion:
    submitted_at: datetime
    raw_score: int | None
    max_score: int
    attempt_id: uuid.UUID | None = None
    exam_session_id: uuid.UUID | None = None


def _now() -> datetime:
    return datetime.now(UTC)


def create_assignment(
    db: Session,
    klass: SchoolClass,
    *,
    task_id: str | None,
    exam_set_id: str | None,
    mode: str,
    title: str | None,
    due_at: datetime | None,
) -> Assignment:
    if (task_id is None) == (exam_set_id is None):
        raise AppError(
            422, "ASSIGNMENT_TARGET", "Bitte genau eine Aufgabe oder einen Prüfungssatz wählen."
        )
    if task_id is not None:
        row = db.get(TaskRow, task_id)
        if row is None or not row.active:
            raise AppError(404, "TASK_NOT_FOUND", "Diese Aufgabe gibt es nicht.")
        default_title = row.title
    else:
        row = db.get(ExamSetRow, exam_set_id)
        if row is None:
            raise AppError(404, "EXAM_SET_NOT_FOUND", "Diesen Prüfungssatz gibt es nicht.")
        default_title = row.title
        mode = "exam"  # sınav seti her zaman sınav modunda çözülür
    if due_at is not None and due_at <= _now():
        raise AppError(422, "DUE_IN_PAST", "Die Abgabefrist muss in der Zukunft liegen.")
    assignment = Assignment(
        class_id=klass.id,
        title=(title or "").strip() or default_title[:150],
        task_id=task_id,
        exam_set_id=exam_set_id,
        mode=mode,
        due_at=due_at,
    )
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return assignment


def find_completion(
    db: Session, a: Assignment, user_id: uuid.UUID, *, link: bool = True
) -> Completion | None:
    """Öğrencinin bu ödevi tamamlayan teslimi (yoksa None). `link`: denemeyi ödeve bağla."""
    if a.task_id is not None:
        q = select(Attempt).where(
            Attempt.user_id == user_id,
            Attempt.task_id == a.task_id,
            Attempt.status == "submitted",
            Attempt.submitted_at >= a.starts_at,
            # Başka bir ödeve bağlanmış deneme bu ödevi tamamlamaz
            (Attempt.assignment_id.is_(None)) | (Attempt.assignment_id == a.id),
        )
        if a.mode == "exam":
            q = q.where(Attempt.mode == "exam")
        attempt = db.scalars(q.order_by(Attempt.submitted_at).limit(1)).first()
        if attempt is None:
            return None
        if link and attempt.assignment_id is None:
            attempt.assignment_id = a.id
            db.commit()
        return Completion(
            attempt.submitted_at, attempt.raw_score, attempt.max_score, attempt_id=attempt.id
        )

    session = db.scalars(
        select(ExamSession)
        .where(
            ExamSession.user_id == user_id,
            ExamSession.exam_set_id == a.exam_set_id,
            ExamSession.status == "finished",
            ExamSession.finished_at >= a.starts_at,
        )
        .order_by(ExamSession.finished_at)
        .limit(1)
    ).first()
    if session is None:
        return None
    if link:
        db.execute(
            update(Attempt)
            .where(Attempt.exam_session_id == session.id, Attempt.assignment_id.is_(None))
            .values(assignment_id=a.id)
        )
        db.commit()
    return Completion(
        session.finished_at, session.raw_score, session.max_score, exam_session_id=session.id
    )


def status_for(a: Assignment, completion: Completion | None, now: datetime | None = None) -> str:
    now = now or _now()
    if completion is None:
        return STATUS_UEBERFAELLIG if a.due_at is not None and a.due_at < now else STATUS_OFFEN
    if a.due_at is not None and completion.submitted_at > a.due_at:
        return STATUS_VERSPAETET
    return STATUS_ERLEDIGT


def assignments_for_student(
    db: Session, user_id: uuid.UUID
) -> list[tuple[Assignment, SchoolClass]]:
    rows = db.execute(
        select(Assignment, SchoolClass)
        .join(SchoolClass, SchoolClass.id == Assignment.class_id)
        .join(ClassMember, ClassMember.class_id == SchoolClass.id)
        .where(ClassMember.user_id == user_id, Assignment.starts_at <= _now())
        .order_by(Assignment.due_at.is_(None), Assignment.due_at, Assignment.created_at)
    ).all()
    return [(a, c) for a, c in rows]


def target_info(db: Session, a: Assignment) -> dict:
    if a.task_id is not None:
        row = db.get(TaskRow, a.task_id)
        return {
            "kind": "task",
            "id": a.task_id,
            "title": row.title if row else a.task_id,
            "skill": row.skill if row else None,
            "task_type": row.task_type if row else None,
            "level": row.level if row else None,
        }
    row = db.get(ExamSetRow, a.exam_set_id)
    return {
        "kind": "exam_set",
        "id": a.exam_set_id,
        "title": row.title if row else a.exam_set_id,
        "skill": row.section if row else None,
        "task_type": None,
        "level": None,
    }
