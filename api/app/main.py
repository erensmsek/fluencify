from pathlib import Path

from fastapi import Depends, FastAPI
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.attempts.router import router as attempts_router
from app.auth.router import router as auth_router
from app.content.router import router as content_router
from app.core.config import get_settings
from app.core.db import get_db
from app.core.errors import register_error_handlers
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

# Ses, görsel ve grafikler: content/media/ → /media/... (P03-T03). Range istekleri desteklenir
# (ses oynatıcıda ileri/geri sarma). Web tarafında next.config.ts /media/* isteklerini buraya iletir.
app.mount(
    "/media",
    StaticFiles(directory=Path(get_settings().content_dir) / "media", check_dir=False),
    name="media",
)


@app.get("/api/health", tags=["system"])
def health(db: Session = Depends(get_db)) -> dict:
    try:
        db.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception:  # noqa: BLE001 – sağlık kontrolü hiçbir zaman çökmemeli
        db_status = "error"
    return {"status": "ok", "db": db_status}
