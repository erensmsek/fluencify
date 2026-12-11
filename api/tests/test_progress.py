"""İlerleme özeti (P06-T05): sabit test verisiyle toplamlar, boş kullanıcı."""

import uuid
from datetime import UTC, datetime, timedelta

import pytest

from app.attempts.models import Attempt
from app.exams.models import ExamSession
from app.progress import router as progress_router
from app.progress.summary import Point, trend
from app.submissions.models import ErrorAnnotation, Feedback, Submission
from tests.conftest import login_as

NOW = datetime(2026, 12, 15, 12, 0, tzinfo=UTC)


@pytest.fixture
def fixed_now(monkeypatch):
    monkeypatch.setattr(progress_router, "_now", lambda: NOW)


def _attempt(db, uid, task_id, raw, mx, days_ago, minutes=10, mode="practice"):
    end = NOW - timedelta(days=days_ago)
    a = Attempt(
        user_id=uid,
        task_id=task_id,
        mode=mode,
        status="submitted",
        started_at=end - timedelta(minutes=minutes),
        submitted_at=end,
        raw_score=raw,
        max_score=mx,
    )
    db.add(a)
    db.flush()
    return a


def _submission(db, uid, task_id, kind, score, days_ago, categories=(), minutes=20):
    end = NOW - timedelta(days=days_ago)
    a = Attempt(
        user_id=uid, task_id=task_id, mode="practice", started_at=end - timedelta(minutes=minutes)
    )
    db.add(a)
    db.flush()
    s = Submission(attempt_id=a.id, kind=kind, text="x", status="done", finished_at=end)
    s.created_at = end
    db.add(s)
    db.flush()
    f = Feedback(submission_id=s.id, score=score, criteria={})
    db.add(f)
    db.flush()
    for c in categories:
        db.add(
            ErrorAnnotation(
                feedback_id=f.id, start=0, end=1, category=c, source="llm", original="x"
            )
        )
    return a


def test_empty_user_gets_valid_empty_summary(user_client, fixed_now):
    r = user_client.get("/api/progress/summary")
    assert r.status_code == 200, r.text
    body = r.json()
    assert [s["skill"] for s in body["skills"]] == ["lesen", "hoeren", "schreiben", "sprechen"]
    assert all(s["count"] == 0 and s["scaled"] is None for s in body["skills"])
    assert body["series"] == [] and body["weak_task_types"] == []
    assert body["error_categories"] == [] and body["simulations"] == []
    assert body["study_seconds_total"] == 0 and body["days"] == 30


def test_summary_totals_with_fixed_data(user_client, db, fixed_now):
    uid = uuid.UUID(user_client.get("/api/auth/me").json()["id"])
    # Lesen: LES-1 3/5 (2 gün önce), 5/5 (1 gün önce); LES-3 1/7 (3 gün önce); 40 gün önce 0/5 (pencere dışı)
    _attempt(db, uid, "ex-les1", 3, 5, 2)
    _attempt(db, uid, "ex-les1", 5, 5, 1)
    _attempt(db, uid, "ex-les3", 1, 7, 3)
    _attempt(db, uid, "ex-les1", 0, 5, 40)
    # Hören: HOE-1 4/8
    _attempt(db, uid, "ex-hoe1", 4, 8, 1)
    # Schreiben: 3 ve 4 puan; Sprechen: 2 puan + puansız (SPR-1 gibi)
    _submission(db, uid, "ex-sch2", "writing", 3, 5, ["grammatik", "grammatik", "wortschatz"])
    _submission(db, uid, "ex-sch2", "writing", 4, 1, ["grammatik", "rechtschreibung"])
    _submission(db, uid, "ex-spr2", "speaking", 2, 2, ["aussprache"])
    _submission(db, uid, "ex-spr2", "speaking", None, 2)
    # Bitmiş simülasyon: 17/35 → 10/20, TDN 4
    db.add(
        ExamSession(
            user_id=uid,
            exam_set_id="ex-lesen-sim",
            status="finished",
            task_ids=[],
            raw_score=17,
            max_score=35,
            finished_at=NOW - timedelta(days=1),
        )
    )
    db.commit()

    body = user_client.get("/api/progress/summary").json()
    skills = {s["skill"]: s for s in body["skills"]}
    lesen = skills["lesen"]
    # (0,6 + 1,0 + 1/7) / 3 = 0,581 → 12/20
    assert lesen["count"] == 3 and lesen["avg_ratio"] == pytest.approx(0.581, abs=1e-3)
    assert lesen["scaled"] == 12 and lesen["tdn"] == "4"
    assert skills["hoeren"]["scaled"] == 10
    sch = skills["schreiben"]
    assert sch["count"] == 2 and sch["avg_ki_score"] == 3.5 and sch["scaled"] == 14
    assert sch["trend"] == 4.0  # 3 → 4 puan: +4 / 20
    assert skills["sprechen"]["count"] == 1 and skills["sprechen"]["scaled"] == 8

    # en zayıf 3 görev tipi
    weak = [(t["task_type"], t["ratio"]) for t in body["weak_task_types"]]
    assert weak == [("LES-3", 0.143), ("SPR-2", 0.4), ("HOE-1", 0.5)]
    les1 = next(t for t in body["task_types"] if t["task_type"] == "LES-1")
    assert les1["count"] == 2 and les1["ratio"] == 0.8

    cats = [(c["skill"], c["category"], c["count"]) for c in body["error_categories"]]
    assert cats == [
        ("schreiben", "grammatik", 3),
        ("schreiben", "rechtschreibung", 1),
        ("schreiben", "wortschatz", 1),
        ("sprechen", "aussprache", 1),
    ]

    sims = body["simulations"]
    assert len(sims) == 1 and (sims[0]["scaled"], sims[0]["tdn"]) == (10, "4")

    # zaman serisi: 1 gün önce Lesen tek deneme 5/5 → 20
    day1 = (NOW - timedelta(days=1)).date().isoformat()
    assert {"date": day1, "skill": "lesen", "scaled": 20.0, "count": 1} in body["series"]

    # çalışma süresi: 5 deneme × 10 dk + 4 gönderim × 20 dk = 130 dk; 10 dk pencere dışı
    assert body["study_seconds_total"] == 130 * 60
    assert body["study_seconds_window"] == 120 * 60

    # başka kullanıcı bu verileri görmez
    user_client.post("/api/auth/logout")
    login_as(user_client, "otto@example.de", "Otto")
    other = user_client.get("/api/progress/summary").json()
    assert other["study_seconds_total"] == 0 and other["simulations"] == []


def test_days_parameter_and_trend():
    p = [Point("lesen", "LES-1", NOW - timedelta(days=i), r) for i, r in enumerate([1, 1, 0, 0])]
    # son 2 (en yeni: 1, 1) − önceki 2 (0, 0) = +20
    assert trend(p) == 20.0
    assert trend(p[:1]) is None


def test_days_query_bounds(user_client, fixed_now):
    assert user_client.get("/api/progress/summary?days=3").status_code == 422
    assert user_client.get("/api/progress/summary?days=90").json()["days"] == 90


def test_requires_login(client):
    assert client.get("/api/progress/summary").status_code == 401


def test_demo_data_gives_meaningful_panel(user_client, db, fixed_now):
    from app.auth.models import User
    from app.progress.demo_data import add_demo_data

    user = db.query(User).one()
    n = add_demo_data(db, user, now=NOW)
    assert n >= 10
    body = user_client.get("/api/progress/summary").json()
    assert sum(s["count"] for s in body["skills"]) == n
    assert {s["skill"] for s in body["skills"] if s["count"]} >= {"lesen", "hoeren"}
    assert len(body["weak_task_types"]) == 3 and len(body["simulations"]) == 2
    assert body["series"] and body["error_categories"] and body["study_seconds_window"] > 0
