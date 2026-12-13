"""Öğretmen API'si (/api/lehrkraft/*) ve öğrencinin sınıf uç noktaları (/api/klassen/*) — P08."""

import uuid

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.deps import get_current_user
from app.auth.models import User
from app.classes import service
from app.classes.deps import require_lehrkraft
from app.classes.models import SchoolClass
from app.classes.schemas import (
    ClassDetail,
    ClassIn,
    ClassOut,
    JoinIn,
    LehrkraftOut,
    MemberOut,
    MyClassOut,
)
from app.core.db import get_db

router = APIRouter(prefix="/api/lehrkraft", tags=["lehrkraft"])
klassen_router = APIRouter(prefix="/api/klassen", tags=["klassen"])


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
