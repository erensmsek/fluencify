from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.orm import Session
from starlette.responses import Response
from starlette.types import Scope

from app.attempts.router import router as attempts_router
from app.auth.router import router as auth_router
from app.cards.router import router as cards_router
from app.classes.router import hausaufgaben_router, klassen_router
from app.classes.router import router as lehrkraft_router
from app.content.router import router as content_router
from app.core.config import get_settings
from app.core.db import get_db
from app.core.errors import register_error_handlers
from app.demo.router import router as demo_router
from app.erklaerungen.router import router as erklaerungen_router
from app.exams.router import router as exams_router
from app.placement.router import router as placement_router
from app.praesentation.router import router as praesentation_router
from app.progress.router import router as progress_router
from app.quiz.live_router import router as quiz_live_router
from app.quiz.router import router as quiz_router
from app.submissions.router import router as submissions_router

app = FastAPI(
    title="Fluencify API",
    version="0.1.0",
    description="Backend der TestDaF-Vorbereitungsplattform Fluencify (digital und papierbasiert).",
)
register_error_handlers(app)
app.include_router(auth_router)
app.include_router(content_router)
app.include_router(attempts_router)
app.include_router(submissions_router)
app.include_router(exams_router)
app.include_router(progress_router)
app.include_router(demo_router)
app.include_router(placement_router)
app.include_router(erklaerungen_router)
app.include_router(lehrkraft_router)  # P08 (A4)
app.include_router(klassen_router)  # P08 (A4)
app.include_router(hausaufgaben_router)  # P08 (A4)
app.include_router(quiz_router)  # P12 (A4)
app.include_router(praesentation_router)  # P13-T04 (A7)
app.include_router(quiz_live_router)  # P12 (A4)
app.include_router(cards_router)


class MediaFiles(StaticFiles):
    """content/media/ servisi; `_` veya `.` ile başlayan yollar (ör. `_sources/`) dışarı verilmez.

    `_sources/` Hören senaryolarını, yani transkriptleri içerir: açık olursa sınav modundaki
    transkript kilidi (GET /api/tasks/{id}/transcripts) atlanabilirdi (P03-T04).
    """

    async def get_response(self, path: str, scope: Scope) -> Response:
        if any(part.startswith(("_", ".")) for part in Path(path).parts):
            raise HTTPException(status_code=404)
        return await super().get_response(path, scope)


# Ses, görsel ve grafikler: content/media/ → /media/... (P03-T03). Range istekleri desteklenir
# (ses oynatıcıda ileri/geri sarma). Web tarafında next.config.ts /media/* isteklerini buraya iletir.
app.mount(
    "/media",
    MediaFiles(directory=Path(get_settings().content_dir) / "media", check_dir=False),
    name="media",
)


@app.get("/api/health", tags=["system"])
def health(db: Session = Depends(get_db)) -> dict:
    try:
        db.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception:  # noqa: BLE001 – sağlık kontrolü hiçbir zaman çökmemeli
        db_status = "error"
    # demo_mode: web, demo yardımcılarını (hazır cevaplar, yedek ses) yalnızca demoda gösterir.
    return {"status": "ok", "db": db_status, "demo_mode": get_settings().demo_mode}
