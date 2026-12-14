import uuid
from datetime import date, datetime, timedelta
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.auth.models import Role


class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    display_name: str = Field(min_length=1, max_length=100)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        return v.strip().lower()

    @field_validator("display_name")
    @classmethod
    def strip_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Name darf nicht leer sein.")
        return v


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        return v.strip().lower()


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: str
    display_name: str
    role: Role
    target_tdn: int | None
    target_tdn_by_skill: dict[str, int] | None = None
    exam_date: date | None
    self_level: str | None = None
    exam_format: str = "digital"
    created_at: datetime


TdnGoal = Literal[3, 4, 5]
MainSkill = Literal["lesen", "hoeren", "schreiben", "sprechen"]
SelfLevel = Literal["A1", "A2", "B1", "B2", "C1"]
ExamFormatChoice = Literal["digital", "papier"]
MAX_EXAM_DATE_YEARS = 3


class ProfileUpdate(BaseModel):
    """PATCH /api/auth/me (P06-T07). Yalnızca gönderilen alanlar değişir; null alanı temizler."""

    model_config = ConfigDict(extra="forbid")

    display_name: str | None = Field(default=None, min_length=1, max_length=100)
    target_tdn: TdnGoal | None = None
    target_tdn_by_skill: dict[MainSkill, TdnGoal] | None = None
    exam_date: date | None = None
    self_level: SelfLevel | None = None
    exam_format: ExamFormatChoice | None = None  # P16-T02; null kabul edilmez (aşağıda)

    @field_validator("exam_format")
    @classmethod
    def exam_format_not_null(cls, v: str | None) -> str:
        if v is None:
            raise ValueError("Bitte wählen Sie eine TestDaF-Version.")
        return v

    @field_validator("display_name")
    @classmethod
    def strip_name(cls, v: str | None) -> str | None:
        if v is None:
            raise ValueError("Name darf nicht leer sein.")
        v = v.strip()
        if not v:
            raise ValueError("Name darf nicht leer sein.")
        return v

    @field_validator("target_tdn_by_skill")
    @classmethod
    def empty_to_none(cls, v: dict | None) -> dict | None:
        return v or None

    @field_validator("exam_date")
    @classmethod
    def plausible_date(cls, v: date | None) -> date | None:
        if v is None:
            return v
        today = date.today()
        if v < today:
            raise ValueError("Der Prüfungstermin liegt in der Vergangenheit.")
        if v > today + timedelta(days=365 * MAX_EXAM_DATE_YEARS):
            raise ValueError("Der Prüfungstermin liegt zu weit in der Zukunft.")
        return v
