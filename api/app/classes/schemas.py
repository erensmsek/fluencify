import uuid
from datetime import datetime
from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator

from app.attempts.schemas import AttemptResult
from app.auth.models import Role
from app.submissions.schemas import SubmissionOut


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
AssignmentStatus = Literal[
    "offen", "ueberfaellig", "erledigt", "verspaetet", "in_bewertung", "bewertung_fehler"
]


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
    fehler_code: str | None = None


# ----------------------------------------------------------------------------- sonuçlar (P08-T05)


class ErgebnisZeile(BaseModel):
    user_id: uuid.UUID
    display_name: str
    status: AssignmentStatus
    submitted_at: datetime | None
    raw_score: int | None = None
    max_score: int | None = None
    ki_score: int | None = None  # yazma/konuşma 0–5 → arayüzde "KI-Einschätzung"
    percent: float | None = None
    fehler_code: str | None = None  # status "bewertung_fehler" ise neden (ör. LLM_UNAVAILABLE)


class SchwierigesItem(BaseModel):
    task_id: str
    item_id: str
    prompt: str
    correct: int
    total: int
    rate: float


class ErgebnisUebersicht(BaseModel):
    assignment: AssignmentOut
    rows: list[ErgebnisZeile]
    average_percent: float | None
    hardest_items: list[SchwierigesItem]


class ItemAnzeige(BaseModel):
    """Okunur soru/cevap/çözüm (kimlikler görev metnine çevrilmiş)."""

    frage: str
    antwort: str | None = None
    loesung: str | None = None


class ErgebnisDetail(BaseModel):
    user_id: uuid.UUID
    display_name: str
    status: AssignmentStatus
    submitted_at: datetime | None
    attempts: list[AttemptResult] = []
    submission: SubmissionOut | None = None
    # attempt_id → item_id → okunur metin; task_id → görev başlığı
    anzeige: dict[str, dict[str, ItemAnzeige]] = {}
    titel: dict[str, str] = {}
