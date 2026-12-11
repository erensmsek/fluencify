import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from app.content.public import TaskPublic


class ExamSetTaskOut(BaseModel):
    task_id: str
    task_type: str
    title: str
    seconds: int


class ExamSetOut(BaseModel):
    id: str
    kind: str
    section: str | None
    exam_format: str
    title: str
    total_seconds: int
    tasks: list[ExamSetTaskOut]


class ExamSetList(BaseModel):
    items: list[ExamSetOut]


class ExamSessionCreate(BaseModel):
    exam_set_id: str
    # Demo hızlandırması (yalnızca DEMO_MODE): süreler bu sayıya bölünür.
    speed: int = Field(default=1, ge=1, le=60)


class TaskAnswer(BaseModel):
    # Hangi göreve ait olduğu: geçerli görev değilse 409 (geri dönülemez).
    task_index: int = Field(ge=0)
    responses: dict[str, Any] = Field(default_factory=dict)


class ExamSessionOut(BaseModel):
    id: uuid.UUID
    exam_set_id: str
    title: str
    section: str | None
    status: str
    index: int  # 0 tabanlı; arayüz "Aufgabe index+1 von total" gösterir
    total: int
    task: TaskPublic | None
    attempt_id: uuid.UUID | None
    deadline: datetime | None
    remaining_seconds: float | None
    task_seconds: int | None
    server_time: datetime
    draft: dict[str, Any] | None
    # Hören tek dinleme kuralı: geçerli denemenin stimulus_id → ilk çalınma anı
    audio_played_at: dict[str, str] = Field(default_factory=dict)
    speed: int


class ExamTaskResult(BaseModel):
    index: int
    task_id: str
    task_type: str
    title: str
    attempt_id: uuid.UUID | None
    raw_score: int
    max_score: int


class ExamResultOut(BaseModel):
    id: uuid.UUID
    exam_set_id: str
    title: str
    section: str | None
    started_at: datetime
    finished_at: datetime | None
    raw_score: int
    max_score: int
    tasks: list[ExamTaskResult]
