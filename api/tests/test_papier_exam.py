"""P16-T04: kâğıt sınav modu (bölüm süresi, serbest gezinme, Antwortbogen'a aktarma)."""

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from app.content.loader import load_content
from app.exams import router as exams_router
from tests.conftest import CONTENT_ROOT, login_as

SET = "papier-lesen-kurz"
TASKS = ["lv2-0001", "lv3-0001"]
BOOKLET = 2600 - 600
TRANSFER = 600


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


@pytest.fixture
def papier_client(client, db):
    """Yalnızca kâğıt LV görevlerini ve kısa seti yükler."""
    from app.content.seed import seed_bundle

    bundle = load_content(Path(CONTENT_ROOT), include_examples=False)
    bundle.tasks = {k: v for k, v in bundle.tasks.items() if k in TASKS}
    bundle.exam_sets = {k: v for k, v in bundle.exam_sets.items() if k == SET}
    seed_bundle(db, bundle, include_drafts=False, include_examples=False)
    login_as(client)
    return client


def _answers(task):
    """Her item için ilk seçenek (bazıları doğru olur)."""
    out = {}
    for item in task["items"]:
        ids = [o["id"] for o in item["options"]]
        out[item["id"]] = ids[0]
    return out


def _start(c):
    r = c.post("/api/exam-sessions", json={"exam_set_id": SET})
    assert r.status_code == 201, r.text
    return r.json()


def test_set_uses_section_time(papier_client):
    es = papier_client.get(f"/api/exam-sets/{SET}").json()
    assert es["exam_format"] == "papier"
    assert es["total_seconds"] == 2600


def test_start_opens_booklet_with_all_tasks(papier_client, clock):
    s = _start(papier_client)
    p = s["papier"]
    assert p["phase"] == "booklet"
    assert [t["id"] for t in p["tasks"]] == TASKS
    assert s["remaining_seconds"] == BOOKLET
    # Çözümler gösterilmez.
    assert all("answer" not in i for t in p["tasks"] for i in t["items"])


def test_free_navigation_within_section(papier_client, clock):
    s = _start(papier_client)
    sid = s["id"]
    lv3 = s["papier"]["tasks"][1]
    r = papier_client.post(
        f"/api/exam-sessions/{sid}/papier/answer",
        json={"task_index": 1, "responses": {lv3["items"][0]["id"]: "j"}},
    )
    assert r.status_code == 200 and r.json()["index"] == 1
    # Geri dönüp ilk metne de cevap yazılabilir.
    r = papier_client.post(
        f"/api/exam-sessions/{sid}/papier/answer", json={"task_index": 0, "responses": {"i1": "a"}}
    )
    body = r.json()
    assert body["index"] == 0
    assert body["papier"]["answers"]["lv2-0001"] == {"i1": "a"}
    assert body["papier"]["answers"]["lv3-0001"] == {lv3["items"][0]["id"]: "j"}


def test_digital_endpoints_are_blocked(papier_client, clock):
    sid = _start(papier_client)["id"]
    r = papier_client.post(f"/api/exam-sessions/{sid}/next", json={"task_index": 0})
    assert r.status_code == 409


def test_booklet_timeout_starts_transfer_then_untransferred_scores_zero(papier_client, clock, db):
    s = _start(papier_client)
    sid = s["id"]
    for i, task in enumerate(s["papier"]["tasks"]):
        papier_client.post(
            f"/api/exam-sessions/{sid}/papier/answer",
            json={"task_index": i, "responses": _answers(task)},
        )
    clock.tick(BOOKLET + 10)
    cur = papier_client.get(f"/api/exam-sessions/{sid}/current").json()
    assert cur["papier"]["phase"] == "transfer"
    assert cur["remaining_seconds"] == pytest.approx(TRANSFER - 10)
    # Kitapçığa artık yazılamaz.
    r = papier_client.post(
        f"/api/exam-sessions/{sid}/papier/answer", json={"task_index": 0, "responses": {}}
    )
    assert r.status_code == 409
    # Yalnızca LV-2 aktarılır, sonra aktarma süresi biter.
    papier_client.post(f"/api/exam-sessions/{sid}/papier/transfer", json={"task_index": 0})
    clock.tick(TRANSFER)
    res = papier_client.get(f"/api/exam-sessions/{sid}/result").json()
    by_task = {t["task_id"]: t for t in res["tasks"]}
    assert by_task["lv3-0001"]["raw_score"] == 0  # aktarılmadı → puanlanmadı
    assert by_task["lv2-0001"]["raw_score"] > 0
    assert res["max_score"] == 20
    assert res["estimate"]["method"] == "papier_linear_v1"


def test_early_antwortbogen_and_hand_in(papier_client, clock):
    s = _start(papier_client)
    sid = s["id"]
    lv2 = s["papier"]["tasks"][0]
    papier_client.post(
        f"/api/exam-sessions/{sid}/papier/answer",
        json={"task_index": 0, "responses": _answers(lv2)},
    )
    r = papier_client.post(f"/api/exam-sessions/{sid}/papier/antwortbogen")
    assert r.json()["papier"]["phase"] == "transfer"
    assert r.json()["remaining_seconds"] == TRANSFER
    papier_client.post(f"/api/exam-sessions/{sid}/papier/transfer", json={"task_index": 0})
    papier_client.post(f"/api/exam-sessions/{sid}/papier/transfer", json={"task_index": 1})
    done = papier_client.post(f"/api/exam-sessions/{sid}/papier/abgeben").json()
    assert done["status"] == "finished"
    assert sorted(done["papier"]["transferred"]) == TASKS
    res = papier_client.get(f"/api/exam-sessions/{sid}/result").json()
    assert res["raw_score"] > 0
    # Bitmiş oturumda aktarma yapılamaz.
    r = papier_client.post(f"/api/exam-sessions/{sid}/papier/transfer", json={"task_index": 0})
    assert r.status_code == 409


def test_resume_keeps_remaining_section_time(papier_client, clock):
    sid = _start(papier_client)["id"]
    clock.tick(600)
    again = papier_client.post("/api/exam-sessions", json={"exam_set_id": SET})
    assert again.status_code == 200
    assert again.json()["id"] == sid
    assert again.json()["remaining_seconds"] == BOOKLET - 600
