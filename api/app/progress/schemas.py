"""İlerleme özeti yanıtı (P06-T05)."""

import uuid
from datetime import date, datetime

from pydantic import BaseModel


class SkillSummary(BaseModel):
    skill: str
    count: int  # pencere içindeki değerlendirilmiş deneme / gönderim sayısı
    avg_ratio: float | None  # 0–1: doğru oranı ya da KI puanı / 5
    avg_ki_score: float | None  # 0–5: yalnızca Schreiben/Sprechen
    scaled: int | None  # tahmini 0–20
    tdn: str | None  # unter3 | 3 | 4 | 5
    trend: float | None  # son denemeler − önceki denemeler (0–20 ölçeğinde)
    last_at: datetime | None


class SeriesPoint(BaseModel):
    date: date
    skill: str
    scaled: float  # o günün ortalaması, 0–20
    count: int


class TaskTypeStat(BaseModel):
    task_type: str
    task_type_name: str | None
    skill: str
    count: int
    ratio: float


class ErrorCategoryStat(BaseModel):
    skill: str  # schreiben | sprechen
    category: str
    count: int


class SimulationEntry(BaseModel):
    id: uuid.UUID
    exam_set_id: str
    title: str
    section: str | None
    finished_at: datetime
    raw_score: int
    max_score: int
    scaled: int | None
    tdn: str


class ProgressSummary(BaseModel):
    days: int
    since: datetime
    skills: list[SkillSummary]
    series: list[SeriesPoint]
    task_types: list[TaskTypeStat]
    weak_task_types: list[TaskTypeStat]  # en zayıf 3 (tam başarı hariç)
    error_categories: list[ErrorCategoryStat]  # beceri başına en sık 3
    simulations: list[SimulationEntry]
    study_seconds_total: int
    study_seconds_window: int
