"""Sınıf işlemleri (P08-T02)."""

import re
import secrets
import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth.models import User
from app.classes.models import ClassMember, SchoolClass
from app.core.errors import AppError

# Karıştırılan karakterler yok (0/O, 1/I/L): kod tahtadan okunup elle yazılıyor.
CODE_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
CODE_LENGTH = 6


def normalize_code(raw: str) -> str:
    """Boşluk ve tireleri atar, büyük harfe çevirir ("abc-123" → "ABC123")."""
    return re.sub(r"[\s\-]", "", raw or "").upper()


def _new_code(db: Session) -> str:
    for _ in range(20):
        code = "".join(secrets.choice(CODE_ALPHABET) for _ in range(CODE_LENGTH))
        if db.scalar(select(SchoolClass.id).where(SchoolClass.join_code == code)) is None:
            return code
    raise AppError(500, "CODE_GENERATION_FAILED", "Es konnte kein Beitrittscode erzeugt werden.")


def create_class(db: Session, teacher: User, name: str) -> SchoolClass:
    klass = SchoolClass(teacher_id=teacher.id, name=name, join_code=_new_code(db))
    db.add(klass)
    db.commit()
    db.refresh(klass)
    return klass


def get_own_class(db: Session, teacher: User, class_id: uuid.UUID) -> SchoolClass:
    """Öğretmenin kendi sınıfı. Yoksa 404, başka öğretmenin sınıfıysa 403."""
    klass = db.get(SchoolClass, class_id)
    if klass is None:
        raise AppError(404, "CLASS_NOT_FOUND", "Diese Klasse gibt es nicht.")
    if klass.teacher_id != teacher.id:
        raise AppError(403, "FORBIDDEN", "Dafür haben Sie keine Berechtigung.")
    return klass


def regenerate_code(db: Session, klass: SchoolClass) -> SchoolClass:
    klass.join_code = _new_code(db)
    db.commit()
    db.refresh(klass)
    return klass


def member_counts(db: Session, class_ids: list[uuid.UUID]) -> dict[uuid.UUID, int]:
    if not class_ids:
        return {}
    rows = db.execute(
        select(ClassMember.class_id, func.count())
        .where(ClassMember.class_id.in_(class_ids))
        .group_by(ClassMember.class_id)
    ).all()
    return {cid: n for cid, n in rows}


def members(db: Session, class_id: uuid.UUID) -> list[tuple[User, ClassMember]]:
    rows = db.execute(
        select(User, ClassMember)
        .join(ClassMember, ClassMember.user_id == User.id)
        .where(ClassMember.class_id == class_id)
        .order_by(User.display_name)
    ).all()
    return [(u, m) for u, m in rows]


def join_class(db: Session, user: User, raw_code: str) -> SchoolClass:
    code = normalize_code(raw_code)
    klass = None
    if len(code) == CODE_LENGTH:
        klass = db.scalar(select(SchoolClass).where(SchoolClass.join_code == code))
    if klass is None:
        raise AppError(404, "CLASS_CODE_INVALID", "Dieser Beitrittscode ist ungültig.")
    if klass.teacher_id == user.id:
        raise AppError(409, "OWN_CLASS", "Sie leiten diese Klasse bereits.")
    if db.get(ClassMember, (klass.id, user.id)) is not None:
        raise AppError(409, "ALREADY_MEMBER", "Sie sind bereits Mitglied dieser Klasse.")
    db.add(ClassMember(class_id=klass.id, user_id=user.id))
    db.commit()
    return klass


def remove_member(db: Session, klass: SchoolClass, user_id: uuid.UUID) -> None:
    member = db.get(ClassMember, (klass.id, user_id))
    if member is None:
        raise AppError(404, "MEMBER_NOT_FOUND", "Diese Person ist nicht in der Klasse.")
    db.delete(member)
    db.commit()


def classes_of_member(db: Session, user: User) -> list[tuple[SchoolClass, User]]:
    rows = db.execute(
        select(SchoolClass, User)
        .join(ClassMember, ClassMember.class_id == SchoolClass.id)
        .join(User, User.id == SchoolClass.teacher_id)
        .where(ClassMember.user_id == user.id)
        .order_by(SchoolClass.name)
    ).all()
    return [(c, t) for c, t in rows]
