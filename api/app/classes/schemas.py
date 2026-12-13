import uuid
from datetime import datetime
from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator

from app.auth.models import Role


class LehrkraftOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: str
    display_name: str
    role: Role


class ClassIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)

    @field_validator("name")
    @classmethod
    def strip_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Name darf nicht leer sein.")
        return v


class ClassOut(BaseModel):
    id: uuid.UUID
    name: str
    join_code: str
    member_count: int
    created_at: datetime


class MemberOut(BaseModel):
    user_id: uuid.UUID
    display_name: str
    email: str
    joined_at: datetime


class ClassDetail(ClassOut):
    members: list[MemberOut]


class JoinIn(BaseModel):
    code: str = Field(min_length=1, max_length=20)


class MyClassOut(BaseModel):
    """Öğrencinin gördüğü sınıf (katılım kodu gösterilmez)."""

    id: uuid.UUID
    name: str
    teacher_name: str


# ----------------------------------------------------------------------------- ödevler (P08-T03)

AssignmentMode = Literal["practice", "exam"]
AssignmentStatus = Literal["offen", "ueberfaellig", "erledigt", "verspaetet"]


class AssignmentIn(BaseModel):
    task_id: str | None = None
    exam_set_id: str | None = None
    mode: AssignmentMode = "practice"
    title: str | None = Field(default=None, max_length=150)
    due_at: AwareDatetime | None = None


class AssignmentTarget(BaseModel):
    kind: Literal["task", "exam_set"]
    id: str
    title: str
    skill: str | None = None
    task_type: str | None = None
    level: str | None = None


class AssignmentOut(BaseModel):
    id: uuid.UUID
    class_id: uuid.UUID
    title: str
    target: AssignmentTarget
    mode: AssignmentMode
    starts_at: datetime
    due_at: datetime | None
    created_at: datetime
    done_count: int
    member_count: int


class StudentAssignmentOut(BaseModel):
    id: uuid.UUID
    title: str
    class_name: str
    target: AssignmentTarget
    mode: AssignmentMode
    due_at: datetime | None
    status: AssignmentStatus
    submitted_at: datetime | None
