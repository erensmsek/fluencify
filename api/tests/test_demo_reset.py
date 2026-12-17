"""P07-T02: demo sıfırlama. Test veritabanında gerçek şema sıfırlaması yapılır."""

from datetime import UTC, datetime

import pytest
from sqlalchemy import func, select, text

from app.ai.cache import AiCacheRow
from app.attempts.models import Attempt
from app.auth.models import User
from app.content.models import TaskRow
from app.core.config import get_settings
from app.core.db import SessionLocal, engine
from app.core.security import verify_password
from app.demo import reset


def _alembic_head() -> str:
    from pathlib import Path

    from alembic.config import Config
    from alembic.script import ScriptDirectory

    api_dir = Path(__file__).resolve().parents[1]
    cfg = Config(str(api_dir / "alembic.ini"))
    # hangi klasörden çalışırsa çalışsın
    cfg.set_main_option("script_location", str(api_dir / "alembic"))
    return ScriptDirectory.from_config(cfg).get_current_head()


PW_L = "lernende-test-1"
PW_F = "fortgeschritten-test-1"


def _settings(**over):
    base = {
        "demo_mode": True,
        "demo_lernende_password": PW_L,
        "demo_fortgeschritten_password": PW_F,
    }
    return get_settings().model_copy(update={**base, **over})


def test_refuses_without_demo_mode():
    with pytest.raises(reset.DemoResetError, match="DEMO_MODE"):
        reset.check_settings(_settings(demo_mode=False))


def test_refuses_without_passwords():
    with pytest.raises(reset.DemoResetError, match="DEMO_FORTGESCHRITTEN_PASSWORD"):
        reset.check_settings(_settings(demo_fortgeschritten_password="kurz"))


def test_main_needs_confirmation(monkeypatch, capsys):
    monkeypatch.setattr(reset, "get_settings", lambda: _settings())
    called = []
    monkeypatch.setattr(reset, "run", lambda **kw: called.append(kw))
    assert reset.main([]) == 2
    assert called == []
    assert "--yes" in capsys.readouterr().err
    assert reset.main(["--yes"]) == 0
    assert called == [{"clear_cache": False}]


def test_main_refuses_without_demo_mode(monkeypatch):
    monkeypatch.setattr(reset, "get_settings", lambda: _settings(demo_mode=False))
    monkeypatch.setattr(reset, "run", lambda **kw: pytest.fail("darf nicht laufen"))
    assert reset.main(["--yes"]) == 2


def _add_noise_and_cache():
    with SessionLocal() as db:
        db.add(User(email="alt@example.de", password_hash="x", display_name="Alt"))
        db.add(
            AiCacheRow(
                key="k1",
                input_hash="h1",
                provider="groq",
                model="m",
                task_kind="schreiben:SCH-1",
                response={"score": 3},
            )
        )
        db.commit()


def _count(model):
    with SessionLocal() as db:
        return db.scalar(select(func.count()).select_from(model))


def test_full_reset_creates_clean_demo_state():
    _add_noise_and_cache()
    logs: list[str] = []
    summary = reset.run(settings=_settings(), terminate_others=False, log=logs.append)

    assert summary["seconds"] < 120
    assert summary["cache_rows_kept"] == 1
    assert _count(AiCacheRow) == 1  # ısıtılmış önbellek korunur
    with SessionLocal() as db:
        emails = set(db.scalars(select(User.email)))
        assert emails == {"demo.lernende@example.de", "demo.fortgeschritten@example.de"}
        lern = db.scalar(select(User).where(User.email == "demo.lernende@example.de"))
        fort = db.scalar(select(User).where(User.email == "demo.fortgeschritten@example.de"))
        assert verify_password(PW_L, lern.password_hash)
        assert verify_password(PW_F, fort.password_hash)
        assert db.scalar(select(func.count()).where(Attempt.user_id == lern.id)) == 0
        assert db.scalar(select(func.count()).where(Attempt.user_id == fort.id)) > 10
        assert fort.target_tdn == 4 and fort.exam_date > datetime.now(UTC).date()
        assert db.scalar(select(func.count()).select_from(TaskRow)) > 0
        version = db.scalar(text("SELECT version_num FROM alembic_version"))
    # Sabit sürüm yerine en son migrasyon: sprintte her akış yeni bir 0010_* ekliyor (P23 §4).
    assert version == _alembic_head()
    assert logs[-1].startswith("Fertig in")
    # Hiçbir modülün demo verisi hata vermemeli (hata sessizce "FEHLER: …" olarak yazılıyordu).
    fehler = {k: v for k, v in summary["module"].items() if str(v).startswith("FEHLER")}
    assert fehler == {}


def test_reset_can_clear_cache():
    _add_noise_and_cache()
    summary = reset.run(
        settings=_settings(), terminate_others=False, clear_cache=True, log=lambda _: None
    )
    assert summary["cache_rows_kept"] == 0
    assert _count(AiCacheRow) == 0


def test_engine_still_usable_after_reset():
    reset.run(settings=_settings(), terminate_others=False, log=lambda _: None)
    with engine.connect() as conn:
        assert conn.scalar(text("SELECT count(*) FROM users")) == 2


def test_reset_without_examples_uses_real_tasks():
    """P24-T04: CONTENT_INCLUDE_EXAMPLES=false → katalogda "(Beispiel)" yok; demo verisi
    (Deniz'in simülasyonları, sınıfın ödevleri) aynı tipteki gerçek görevlerle kurulur."""
    from app.classes.models import Assignment
    from app.exams.models import ExamSession

    summary = reset.run(
        settings=_settings(content_include_examples=False, demo_lehrkraft_password="lehrkraft-1"),
        terminate_others=False,
        log=lambda _: None,
    )
    fehler = {k: v for k, v in summary["module"].items() if str(v).startswith("FEHLER")}
    assert fehler == {}
    with SessionLocal() as db:
        assert db.scalar(select(func.count()).where(TaskRow.is_example.is_(True))) == 0
        assert not db.scalar(select(func.count()).where(Attempt.task_id.like("ex-%")))
        titles = {a.task_id or a.exam_set_id for a in db.scalars(select(Assignment))}
        assert titles and not any(t.startswith("ex-") for t in titles)
        assert len(titles) == 5  # Lesen, Schreiben, Hören, Sprechen, Simulation
        sims = db.scalars(
            select(ExamSession).where(ExamSession.exam_set_id == "lesen-sim-01")
        ).all()
        assert len(sims) == 2
        for s in sims:
            # Görev ayrıntısı: sonuç sayfasında "Ergebnis nach Aufgabentyp" dolu
            attempts = db.scalars(select(Attempt).where(Attempt.exam_session_id == s.id)).all()
            assert len(attempts) == len(s.task_ids) == 7
            assert s.raw_score == sum(a.raw_score for a in attempts)
            assert all(a.responses for a in attempts)  # "Lösungen ansehen" puanla tutarlı
        first, last = sorted(sims, key=lambda s: s.finished_at)
        assert last.raw_score > first.raw_score  # gelişme görünür
