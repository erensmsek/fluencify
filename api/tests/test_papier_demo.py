"""P24-T02 (A7): kâğıt TestDaF demo verisi — Deniz'in bitmiş kâğıt LV sonucu."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.config import get_settings
from app.core.db import SessionLocal
from app.demo import reset, seed
from app.exams.models import ExamSession
from app.main import app
from tests.conftest import CONTENT_ROOT

PW_F = "fortgeschritten-test-1"


def _settings():
    return get_settings().model_copy(
        update={
            "demo_mode": True,
            "demo_lernende_password": "lernende-test-1",
            "demo_fortgeschritten_password": PW_F,
            "demo_lehrkraft_password": "lehrkraft-test-1",
        }
    )


@pytest.fixture
def papier_content(db):
    """Kâğıt LV görevlerini ve kısa seti test veritabanına yükler."""
    from app.content.loader import load_content
    from app.content.seed import seed_bundle

    bundle = load_content(Path(CONTENT_ROOT), include_examples=False)
    bundle.tasks = {k: v for k, v in bundle.tasks.items() if k in ("lv2-0001", "lv3-0001")}
    bundle.exam_sets = {k: v for k, v in bundle.exam_sets.items() if k == "papier-lesen-kurz"}
    seed_bundle(db, bundle, include_drafts=False, include_examples=False)
    db.commit()  # reset kendi oturumunu açar; açık işlem kilit bırakmasın


def test_papier_module_is_discovered():
    assert "papier" in [n for n, _ in seed.seed_functions()]


def test_deniz_has_finished_papier_reading_result(papier_content):
    summary = reset.run(settings=_settings(), terminate_others=False, log=lambda _: None)
    assert summary["module"]["papier"] == {"papier_sessions": 1, "raw_score": 13, "max_score": 20}

    with SessionLocal() as db:
        s = db.scalars(
            select(ExamSession).where(ExamSession.exam_set_id == "papier-lesen-kurz")
        ).one()
        sid = s.id

    c = TestClient(app)
    r = c.post(
        "/api/auth/login",
        json={"email": get_settings().demo_fortgeschritten_email, "password": PW_F},
    )
    assert r.status_code == 200
    res = c.get(f"/api/exam-sessions/{sid}/result").json()
    assert res["raw_score"] == 13 and res["max_score"] == 20
    assert res["estimate"]["method"] == "papier_linear_v1"
    # Deniz'in sürüm seçimi değişmez (dijital demo senaryosu).
    assert c.get("/api/auth/me").json()["exam_format"] == "digital"

    # Tekrar çalıştırılabilir ve aynı sonucu verir.
    again = reset.run(settings=_settings(), terminate_others=False, log=lambda _: None)
    assert again["module"]["papier"] == summary["module"]["papier"]
