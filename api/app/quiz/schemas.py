import uuid
from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class QuizOption(BaseModel):
    id: str
    text: str


class QuizQuestion(BaseModel):
    key: str
    task_id: str
    item_id: str
    gap_id: str | None = None
    prompt: str
    options: list[QuizOption]
    answer: str


class CandidateQuestion(QuizQuestion):
    task_title: str
    skill: str
    level: str


class QuizIn(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    question_seconds: int = Field(default=20, ge=10, le=60)
    question_keys: list[str] = Field(min_length=1, max_length=20)

    @field_validator("title")
    @classmethod
    def strip_title(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Titel darf nicht leer sein.")
        return v

    @field_validator("question_keys")
    @classmethod
    def unique_keys(cls, v: list[str]) -> list[str]:
        if len(set(v)) != len(v):
            raise ValueError("Jede Frage darf nur einmal vorkommen.")
        return v


class QuizSummary(BaseModel):
    id: uuid.UUID
    title: str
    question_seconds: int
    question_count: int
    created_at: datetime
    last_run_at: datetime | None = None


class QuizRunRow(BaseModel):
    rank: int
    nickname: str
    score: int
    correct: int


class QuizRunStat(BaseModel):
    key: str
    prompt: str
    correct: int
    answered: int
    players: int


class QuizRunOut(BaseModel):
    """Biten canlı oturum (P12-T02'de kaydedilir, önizlemede "Letzte Runden")."""

    id: uuid.UUID
    started_at: datetime
    finished_at: datetime
    leaderboard: list[QuizRunRow]
    question_stats: list[QuizRunStat]


class QuizOut(QuizSummary):
    questions: list[QuizQuestion]
    runs: list[QuizRunOut] = []  # en yeni önce, en çok 5
