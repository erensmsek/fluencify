import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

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
