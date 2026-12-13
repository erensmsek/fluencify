"""Sınav oturumu (P06-T01): sıra, süre, geri dönememe, sürdürme."""

import uuid
from datetime import UTC, datetime, timedelta

import pytest

from app.content.router import get_task_or_404
from app.exams import router as exams_router
from app.exams.timing import task_seconds

SET = "ex-lesen-sim"
TASKS = ["ex-les1", "ex-les2", "ex-les3", "ex-les4", "ex-les5", "ex-les6", "ex-les7"]


class Clock:
    def __init__(self):
        self.now = datetime(2026, 12, 15, 10, 0, tzinfo=UTC)

    def __call__(self):
        return self.now

    def tick(self, seconds):
        self.now += timedelta(seconds=seconds)


@pytest.fixture
def clock(monkeypatch):
    c = Clock()
    monkeypatch.setattr(exams_router, "_now", c)
    return c


def _start(client, **kw):
    r = client.post("/api/exam-sessions", json={"exam_set_id": SET, **kw})
    assert r.status_code in (200, 201), r.text
    return r


def test_exam_set_info(user_client):
    body = user_client.get(f"/api/exam-sets/{SET}").json()
    assert [t["task_id"] for t in body["tasks"]] == TASKS
    assert [t["seconds"] for t in body["tasks"]] == [240, 300, 900, 360, 540, 420, 420]
    assert body["total_seconds"] == 3180  # 53 dk
    assert user_client.get("/api/exam-sets/yok").status_code == 404
    listed = user_client.get("/api/exam-sets").json()["items"]
    assert SET in [x["id"] for x in listed]  # P07-T03: ex-kurz-sim de listede


def test_start_shows_first_task_without_solutions(user_client, clock):
    r = _start(user_client)
    assert r.status_code == 201
    s = r.json()
    assert (s["index"], s["total"], s["status"]) == (0, 7, "active")
    assert s["task"]["id"] == "ex-les1"
    assert s["remaining_seconds"] == 240 and s["task_seconds"] == 240
    assert s["attempt_id"]
    # aynı set tekrar başlatılırsa yarıda kalan oturum döner
    again = _start(user_client)
    assert again.status_code == 200 and again.json()["id"] == s["id"]


def test_next_scores_and_previous_task_is_closed(user_client, clock, db):
    s = _start(user_client).json()
    sid = s["id"]
    r = user_client.post(f"/api/exam-sessions/{sid}/next", json={"task_index": 0, "responses": {}})
    assert r.status_code == 200 and r.json()["index"] == 1
    # önceki göreve cevap → 409
    for path in ("answer", "next"):
        r = user_client.post(
            f"/api/exam-sessions/{sid}/{path}", json={"task_index": 0, "responses": {"x": "a"}}
        )
        assert r.status_code == 409 and r.json()["error"]["code"] == "TASK_CLOSED"
    # ileri atlama da yok
    r = user_client.post(
        f"/api/exam-sessions/{sid}/answer", json={"task_index": 3, "responses": {}}
    )
    assert r.status_code == 409


def test_timeout_closes_task_with_draft_and_advances(user_client, clock, db):
    from app.attempts.models import Attempt

    sid = _start(user_client).json()["id"]
    task = get_task_or_404(db, "ex-les1")
    item = task.items[0]
    r = user_client.post(
        f"/api/exam-sessions/{sid}/answer", json={"task_index": 0, "responses": {item.id: "x"}}
    )
    assert r.status_code == 200 and r.json()["draft"] == {item.id: "x"}

    clock.tick(240 + 4)  # tolerans içinde: hâlâ aynı görev
    assert user_client.get(f"/api/exam-sessions/{sid}/current").json()["index"] == 0
    clock.tick(2)  # 246 sn > 240 + 5
    cur = user_client.get(f"/api/exam-sessions/{sid}/current").json()
    assert cur["index"] == 1
    # sıradaki görevin süresi öncekinin bitişinden başlar: 300 - 6
    assert cur["remaining_seconds"] == pytest.approx(294)
    first = db.query(Attempt).filter_by(exam_session_id=uuid.UUID(sid), task_id="ex-les1").one()
    assert first.status == "submitted"
    assert {r.item_id: r.response for r in first.responses}[item.id] == "x"
    # süresi dolmuş göreve geç gelen cevap → 409
    r = user_client.post(
        f"/api/exam-sessions/{sid}/answer", json={"task_index": 0, "responses": {}}
    )
    assert r.status_code == 409


def test_resume_after_leaving_keeps_task_and_remaining_time(user_client, clock):
    sid = _start(user_client).json()["id"]
    user_client.post(f"/api/exam-sessions/{sid}/next", json={"task_index": 0, "responses": {}})
    clock.tick(100)
    cur = user_client.get(f"/api/exam-sessions/{sid}/current").json()
    assert cur["index"] == 1 and cur["remaining_seconds"] == pytest.approx(200)
    # "Simulation starten" yeniden → aynı oturum, aynı görev
    again = _start(user_client).json()
    assert again["id"] == sid and again["index"] == 1
    assert again["remaining_seconds"] == pytest.approx(200)


def test_long_absence_expires_everything_and_result(user_client, clock):
    sid = _start(user_client).json()["id"]
    assert user_client.get(f"/api/exam-sessions/{sid}/result").status_code == 409
    clock.tick(3180 + 60)
    cur = user_client.get(f"/api/exam-sessions/{sid}/current").json()
    assert cur["status"] == "finished" and cur["task"] is None
    res = user_client.get(f"/api/exam-sessions/{sid}/result").json()
    assert [t["task_id"] for t in res["tasks"]] == TASKS
    assert res["raw_score"] == 0 and res["max_score"] == sum(t["max_score"] for t in res["tasks"])
    # biten oturumdan sonra aynı set → yeni oturum
    new = _start(user_client)
    assert new.status_code == 201 and new.json()["id"] != sid


def test_full_run_scores_correct_answers(user_client, clock, db):
    from app.attempts.scoring import solution_for

    sid = _start(user_client).json()["id"]
    for i, tid in enumerate(TASKS):
        task = get_task_or_404(db, tid)
        answers = {it.id: solution_for(it) for it in task.items}
        r = user_client.post(
            f"/api/exam-sessions/{sid}/next", json={"task_index": i, "responses": answers}
        )
        assert r.status_code == 200, r.text
        clock.tick(30)
    assert r.json()["status"] == "finished"
    res = user_client.get(f"/api/exam-sessions/{sid}/result").json()
    assert res["raw_score"] == res["max_score"] > 0
    assert res["estimate"] == {"method": "linear_v1", "scaled": 20, "tdn": "5"}
    assert not any(x["weak"] for x in res["by_type"])


def test_result_estimate_weak_types_and_solutions_after_finish(user_client, clock, db):
    from app.attempts.scoring import solution_for

    sid = _start(user_client).json()["id"]
    # ilk iki görev tam doğru, kalanlar boş
    for i, tid in enumerate(TASKS[:2]):
        task = get_task_or_404(db, tid)
        answers = {it.id: solution_for(it) for it in task.items}
        user_client.post(
            f"/api/exam-sessions/{sid}/next", json={"task_index": i, "responses": answers}
        )
    first = user_client.get(f"/api/exam-sessions/{sid}/current").json()
    from sqlalchemy import select

    from app.attempts.models import Attempt

    attempt_id = db.scalar(
        select(Attempt.id).where(
            Attempt.exam_session_id == uuid.UUID(sid), Attempt.task_id == TASKS[0]
        )
    )
    # oturum sürerken çözümler kapalı
    hidden = user_client.get(f"/api/attempts/{attempt_id}").json()
    assert all(it["solution"] is None for it in hidden["items"])
    assert first["index"] == 2

    clock.tick(3180 + 60)
    res = user_client.get(f"/api/exam-sessions/{sid}/result").json()
    raw, mx = res["raw_score"], res["max_score"]
    assert raw == sum(t["max_score"] for t in res["tasks"][:2])
    assert res["estimate"]["scaled"] == int(20 * raw / mx + 0.5)
    by_type = {x["task_type"]: x for x in res["by_type"]}
    assert by_type["LES-1"]["ratio"] == 1.0 and not by_type["LES-1"]["weak"]
    assert sum(x["weak"] for x in res["by_type"]) == 2
    # hepsi %0: en çok puan kaybedilen iki tip (LES-3 ve LES-5, 7'şer puan)
    assert {x["task_type"] for x in res["by_type"] if x["weak"]} == {"LES-3", "LES-5"}
    assert all(x["skill"] == "lesen" for x in res["by_type"])
    assert by_type["LES-3"]["task_type_name"]
    # oturum bitince çözümler ve açıklamalar açılır
    shown = user_client.get(f"/api/attempts/{attempt_id}").json()
    assert all(it["solution"] is not None for it in shown["items"])


def test_other_users_session_is_hidden(user_client, client, clock):
    from tests.conftest import login_as

    sid = _start(user_client).json()["id"]
    login_as(client, email="max@example.de", name="Max")
    assert client.get(f"/api/exam-sessions/{sid}/current").status_code == 404


def test_speed_only_in_demo_mode(user_client, clock, monkeypatch):
    r = user_client.post("/api/exam-sessions", json={"exam_set_id": SET, "speed": 10})
    assert r.status_code == 403
    from app.core.config import get_settings

    monkeypatch.setattr(get_settings(), "demo_mode", True)
    s = _start(user_client, speed=10).json()
    assert s["task_seconds"] == 24 and s["speed"] == 10


def test_task_seconds_for_listening_and_speaking(seeded, db):
    hoe = get_task_or_404(db, "ex-hoe1")
    t = hoe.timing
    secs = task_seconds(hoe)
    assert secs > (t.preview_seconds or 0) + (t.review_seconds or 0) + 30  # ses süresi eklendi
    spr = get_task_or_404(db, "ex-spr3")
    assert task_seconds(spr) == 240 + 30 + 120 + 30
