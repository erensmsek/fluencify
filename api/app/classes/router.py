"""Öğretmen API'si (/api/lehrkraft/*) ve öğrencinin sınıf uç noktaları (/api/klassen/*) — P08."""

import uuid

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.attempts.models import Attempt
from app.attempts.router import _result as attempt_result  # salt okunur sonuç (çözümlerle)
from app.auth.deps import get_current_user
from app.auth.models import User
from app.classes import anzeige, service
from app.classes import assignments as hausaufgaben
from app.classes.deps import require_lehrkraft
from app.classes.models import Assignment, SchoolClass
from app.classes.schemas import (
    AssignmentIn,
    AssignmentOut,
    AssignmentTarget,
    ClassDetail,
    ClassIn,
    ClassOut,
    ErgebnisDetail,
    ErgebnisUebersicht,
    ErgebnisZeile,
    ItemAnzeige,
    JoinIn,
    LehrkraftOut,
    MemberOut,
    MyClassOut,
    SchwierigesItem,
    StudentAssignmentOut,
)
from app.content.models import TaskRow
from app.content.router import get_task_or_404
from app.core.db import get_db
from app.core.errors import AppError
from app.submissions.models import Submission
from app.submissions.router import _out as submission_out  # KI geri bildirimi dahil

router = APIRouter(prefix="/api/lehrkraft", tags=["lehrkraft"])
klassen_router = APIRouter(prefix="/api/klassen", tags=["klassen"])
hausaufgaben_router = APIRouter(prefix="/api/hausaufgaben", tags=["hausaufgaben"])


def _class_out(klass: SchoolClass, count: int) -> ClassOut:
    return ClassOut(
        id=klass.id,
        name=klass.name,
        join_code=klass.join_code,
        member_count=count,
        created_at=klass.created_at,
    )


def _class_detail(db: Session, klass: SchoolClass) -> ClassDetail:
    rows = service.members(db, klass.id)
    return ClassDetail(
        **_class_out(klass, len(rows)).model_dump(),
        members=[
            MemberOut(
                user_id=u.id, display_name=u.display_name, email=u.email, joined_at=m.joined_at
            )
            for u, m in rows
        ],
    )


# ----------------------------------------------------------------------------- öğretmen


@router.get("/me", response_model=LehrkraftOut)
def lehrkraft_me(user: User = Depends(require_lehrkraft)) -> User:
    """Öğretmen görünümünün giriş noktası. Öğrenci 403 `FORBIDDEN` alır."""
    return user


@router.get("/klassen", response_model=list[ClassOut])
def list_classes(
    user: User = Depends(require_lehrkraft), db: Session = Depends(get_db)
) -> list[ClassOut]:
    classes = db.scalars(
        select(SchoolClass)
        .where(SchoolClass.teacher_id == user.id)
        .order_by(SchoolClass.created_at)
    ).all()
    counts = service.member_counts(db, [c.id for c in classes])
    return [_class_out(c, counts.get(c.id, 0)) for c in classes]


@router.post("/klassen", response_model=ClassDetail, status_code=status.HTTP_201_CREATED)
def create_class(
    body: ClassIn, user: User = Depends(require_lehrkraft), db: Session = Depends(get_db)
) -> ClassDetail:
    return _class_detail(db, service.create_class(db, user, body.name))


@router.get("/klassen/{class_id}", response_model=ClassDetail)
def get_class(
    class_id: uuid.UUID, user: User = Depends(require_lehrkraft), db: Session = Depends(get_db)
) -> ClassDetail:
    return _class_detail(db, service.get_own_class(db, user, class_id))


@router.patch("/klassen/{class_id}", response_model=ClassDetail)
def rename_class(
    class_id: uuid.UUID,
    body: ClassIn,
    user: User = Depends(require_lehrkraft),
    db: Session = Depends(get_db),
) -> ClassDetail:
    klass = service.get_own_class(db, user, class_id)
    klass.name = body.name
    db.commit()
    db.refresh(klass)
    return _class_detail(db, klass)


@router.post("/klassen/{class_id}/code", response_model=ClassDetail)
def regenerate_code(
    class_id: uuid.UUID, user: User = Depends(require_lehrkraft), db: Session = Depends(get_db)
) -> ClassDetail:
    """Yeni katılım kodu üretir; eski kod hemen geçersiz olur. Üyeler sınıfta kalır."""
    return _class_detail(db, service.regenerate_code(db, service.get_own_class(db, user, class_id)))


@router.delete("/klassen/{class_id}/mitglieder/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_member(
    class_id: uuid.UUID,
    user_id: uuid.UUID,
    user: User = Depends(require_lehrkraft),
    db: Session = Depends(get_db),
) -> Response:
    service.remove_member(db, service.get_own_class(db, user, class_id), user_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete("/klassen/{class_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_class(
    class_id: uuid.UUID, user: User = Depends(require_lehrkraft), db: Session = Depends(get_db)
) -> Response:
    db.delete(service.get_own_class(db, user, class_id))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ----------------------------------------------------------------------------- ödevler (öğretmen)


def _assignment_out(db: Session, a: Assignment, member_ids: list[uuid.UUID]) -> AssignmentOut:
    done = sum(1 for uid in member_ids if hausaufgaben.find_completion(db, a, uid) is not None)
    return AssignmentOut(
        id=a.id,
        class_id=a.class_id,
        title=a.title,
        target=AssignmentTarget(**hausaufgaben.target_info(db, a)),
        mode=a.mode,
        starts_at=a.starts_at,
        due_at=a.due_at,
        created_at=a.created_at,
        done_count=done,
        member_count=len(member_ids),
    )


def _get_own_assignment(db: Session, teacher: User, assignment_id: uuid.UUID) -> Assignment:
    a = db.get(Assignment, assignment_id)
    if a is None:
        raise AppError(404, "ASSIGNMENT_NOT_FOUND", "Diese Hausaufgabe gibt es nicht.")
    service.get_own_class(db, teacher, a.class_id)  # başka öğretmenin ödevi → 403
    return a


@router.get("/klassen/{class_id}/hausaufgaben", response_model=list[AssignmentOut])
def list_assignments(
    class_id: uuid.UUID, user: User = Depends(require_lehrkraft), db: Session = Depends(get_db)
) -> list[AssignmentOut]:
    klass = service.get_own_class(db, user, class_id)
    member_ids = [u.id for u, _ in service.members(db, klass.id)]
    rows = db.scalars(
        select(Assignment)
        .where(Assignment.class_id == klass.id)
        .order_by(Assignment.created_at.desc())
    ).all()
    return [_assignment_out(db, a, member_ids) for a in rows]


@router.post(
    "/klassen/{class_id}/hausaufgaben",
    response_model=AssignmentOut,
    status_code=status.HTTP_201_CREATED,
)
def create_assignment(
    class_id: uuid.UUID,
    body: AssignmentIn,
    user: User = Depends(require_lehrkraft),
    db: Session = Depends(get_db),
) -> AssignmentOut:
    klass = service.get_own_class(db, user, class_id)
    a = hausaufgaben.create_assignment(
        db,
        klass,
        task_id=body.task_id,
        exam_set_id=body.exam_set_id,
        mode=body.mode,
        title=body.title,
        due_at=body.due_at,
    )
    return _assignment_out(db, a, [u.id for u, _ in service.members(db, klass.id)])


@router.delete("/hausaufgaben/{assignment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_assignment(
    assignment_id: uuid.UUID, user: User = Depends(require_lehrkraft), db: Session = Depends(get_db)
) -> Response:
    a = _get_own_assignment(db, user, assignment_id)
    # Bağlı denemeler silinmez, yalnızca bağ kalkar (öğrencinin geçmişi korunur).
    db.execute(update(Attempt).where(Attempt.assignment_id == a.id).values(assignment_id=None))
    db.delete(a)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ----------------------------------------------------------------------------- sonuçlar (öğretmen, P08-T05)


@router.get("/hausaufgaben/{assignment_id}/ergebnisse", response_model=ErgebnisUebersicht)
def assignment_results(
    assignment_id: uuid.UUID, user: User = Depends(require_lehrkraft), db: Session = Depends(get_db)
) -> ErgebnisUebersicht:
    """Ödev başına sonuç tablosu: öğrenci, durum, puan/KI puanı, teslim, ortalama, en zor item'lar."""
    a = _get_own_assignment(db, user, assignment_id)
    members = service.members(db, a.class_id)
    rows = []
    for u, _ in members:
        c = hausaufgaben.find_completion(db, a, u.id)
        rows.append(
            ErgebnisZeile(
                user_id=u.id,
                display_name=u.display_name,
                status=hausaufgaben.status_for(a, c),
                submitted_at=c.submitted_at if c else None,
                raw_score=c.raw_score if c else None,
                max_score=c.max_score if c and c.ki_score is None else None,
                ki_score=c.ki_score if c else None,
                percent=hausaufgaben.percent_of(c),
                fehler_code=c.fehler_code if c else None,
            )
        )
    scored = [r.percent for r in rows if r.percent is not None]
    return ErgebnisUebersicht(
        assignment=_assignment_out(db, a, [u.id for u, _ in members]),
        rows=rows,
        average_percent=round(sum(scored) / len(scored), 1) if scored else None,
        hardest_items=[SchwierigesItem(**x) for x in hausaufgaben.hardest_items(db, a)],
    )


@router.get("/hausaufgaben/{assignment_id}/ergebnisse/{user_id}", response_model=ErgebnisDetail)
def assignment_result_detail(
    assignment_id: uuid.UUID,
    user_id: uuid.UUID,
    user: User = Depends(require_lehrkraft),
    db: Session = Depends(get_db),
) -> ErgebnisDetail:
    """Bir öğrencinin bu ödevdeki cevapları ve KI geri bildirimi (salt okunur)."""
    a = _get_own_assignment(db, user, assignment_id)
    student = next((u for u, _ in service.members(db, a.class_id) if u.id == user_id), None)
    if student is None:
        raise AppError(404, "MEMBER_NOT_FOUND", "Diese Person ist nicht in der Klasse.")
    c = hausaufgaben.find_completion(db, a, student.id)
    detail = ErgebnisDetail(
        user_id=student.id,
        display_name=student.display_name,
        status=hausaufgaben.status_for(a, c),
        submitted_at=c.submitted_at if c else None,
    )
    if c is None:
        return detail
    if c.exam_session_id is not None:
        attempts = db.scalars(
            select(Attempt)
            .where(Attempt.exam_session_id == c.exam_session_id, Attempt.status == "submitted")
            .order_by(Attempt.started_at)
        ).all()
    elif c.submission_id is not None:
        # Yazma/konuşma: puan ve metin KI tesliminden gelir (aşağıda). Denemenin otomatik
        # puanlanan satırı ("Ihr Text: keine Antwort", kırmızı ✗) yanıltıcı olurdu.
        attempts = []
    else:
        attempts = [db.get(Attempt, c.attempt_id)]
    for att in attempts:
        if att is not None and att.status == "submitted":
            result = attempt_result(att, get_task_or_404(db, att.task_id), True)
            detail.attempts.append(result)
            row = db.get(TaskRow, att.task_id)
            content = row.content if row else {}
            detail.titel[att.task_id] = str(content.get("title") or att.task_id)
            items = {str(i.get("id")): i for i in content.get("items") or []}
            detail.anzeige[str(att.id)] = {
                r.item_id: ItemAnzeige(
                    frage=anzeige.frage(items.get(r.item_id, {"id": r.item_id})),
                    antwort=anzeige.wert(items.get(r.item_id, {}), r.response),
                    loesung=anzeige.wert(items.get(r.item_id, {}), r.solution),
                )
                for r in result.items
            }
    if c.submission_id is not None:
        detail.submission = submission_out(db.get(Submission, c.submission_id))
    return detail


# ----------------------------------------------------------------------------- öğrenci


@klassen_router.get("", response_model=list[MyClassOut])
def my_classes(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> list[MyClassOut]:
    return [
        MyClassOut(id=c.id, name=c.name, teacher_name=t.display_name)
        for c, t in service.classes_of_member(db, user)
    ]


@klassen_router.post("/beitreten", response_model=MyClassOut)
def join_class(
    body: JoinIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> MyClassOut:
    """Öğrenci katılım koduyla sınıfa katılır (büyük/küçük harf, boşluk ve tire önemsiz)."""
    klass = service.join_class(db, user, body.code)
    teacher = db.get(User, klass.teacher_id)
    return MyClassOut(
        id=klass.id, name=klass.name, teacher_name=teacher.display_name if teacher else ""
    )


@hausaufgaben_router.get("", response_model=list[StudentAssignmentOut])
def my_assignments(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> list[StudentAssignmentOut]:
    """Öğrencinin bütün sınıflarındaki ödevler ve durumları (offen/ueberfaellig/erledigt/verspaetet)."""
    out = []
    for a, klass in hausaufgaben.assignments_for_student(db, user.id):
        done = hausaufgaben.find_completion(db, a, user.id)
        out.append(
            StudentAssignmentOut(
                id=a.id,
                title=a.title,
                class_name=klass.name,
                target=AssignmentTarget(**hausaufgaben.target_info(db, a)),
                mode=a.mode,
                due_at=a.due_at,
                status=hausaufgaben.status_for(a, done),
                submitted_at=done.submitted_at if done else None,
                fehler_code=done.fehler_code if done else None,
            )
        )
    return out
