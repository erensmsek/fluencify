"""Sunum modu (P13-T04, F-75): öğretmen bir görevi sınıfta tahtada gösterir.

Öğrenci API'si (`/api/tasks/{id}`) çözümleri gizler. Sunumda öğretmen çözümü istediği anda
açabilmeli; bu yüzden çözümler yalnızca Lehrkraft/Admin rolüne ayrı bir uçtan verilir.
"""

from typing import Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.attempts.scoring import solution_for
from app.auth.models import User
from app.classes.deps import require_lehrkraft
from app.content.public import TaskPublic, public_task
from app.content.router import get_task_or_404
from app.core.db import get_db

router = APIRouter(prefix="/api/praesentation", tags=["praesentation"])


class ItemSolution(BaseModel):
    item_id: str
    solution: Any = None
    explanation: str | None = None


class PresentationOut(BaseModel):
    task: TaskPublic
    solutions: list[ItemSolution]
    # Canlı quize dönüştürülebilecek sorular (P12 soru anahtarı: "<task_id>:<item_id>").
    quiz_keys: list[str]


@router.get("/{task_id}", response_model=PresentationOut)
def presentation(
    task_id: str, _: User = Depends(require_lehrkraft), db: Session = Depends(get_db)
) -> PresentationOut:
    task = get_task_or_404(db, task_id)
    return PresentationOut(
        task=public_task(task),
        solutions=[
            ItemSolution(
                item_id=i.id,
                solution=solution_for(i),
                explanation=getattr(i, "explanation", None),
            )
            for i in task.items
        ],
        quiz_keys=[f"{task.id}:{i.id}" for i in task.items if i.type == "single_choice"][:20],
    )
