"""Demo yardımcıları (P07-T01). Yalnızca DEMO_MODE=true iken; aksi hâlde 404."""

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.auth.deps import get_current_user
from app.auth.models import User
from app.core.config import get_settings
from app.core.errors import AppError
from app.demo.answers import load_answers

router = APIRouter(prefix="/api/demo", tags=["demo"])


class DemoAnswerOut(BaseModel):
    task_id: str
    kind: str
    text: str | None
    audio_url: str | None


@router.get("/answers/{task_id}", response_model=DemoAnswerOut)
def demo_answer(task_id: str, user: User = Depends(get_current_user)) -> DemoAnswerOut:
    answer = load_answers().get(task_id) if get_settings().demo_mode else None
    if answer is None:
        raise AppError(404, "NO_DEMO_ANSWER", "Für diese Aufgabe gibt es keine Demo-Antwort.")
    return DemoAnswerOut(
        task_id=answer.task_id, kind=answer.kind, text=answer.text, audio_url=answer.audio_url
    )
