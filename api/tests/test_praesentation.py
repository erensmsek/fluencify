"""P13-T04: sunum modu – çözümler yalnızca öğretmene."""

from app.classes import create_teacher as ct
from tests.conftest import login_as

PASSWORT = "geheim-123"


def _teacher(client, db):
    ct.ensure_teacher(db, "weber@example.de", "Frau Weber", PASSWORT)
    res = client.post("/api/auth/login", json={"email": "weber@example.de", "password": PASSWORT})
    assert res.status_code == 200


def test_teacher_gets_task_with_solutions(client, db, seeded):
    _teacher(client, db)
    task = seeded.tasks["ex-les3"]
    res = client.get("/api/praesentation/ex-les3")
    assert res.status_code == 200
    body = res.json()
    assert body["task"]["id"] == "ex-les3"
    sol = {s["item_id"]: s["solution"] for s in body["solutions"]}
    assert sol == {i.id: i.answer for i in task.items}
    # Seçmeli sorular canlı quiz anahtarı olur.
    assert body["quiz_keys"] == [f"ex-les3:{i.id}" for i in task.items]


def test_quiz_keys_work_with_live_quiz(client, db, seeded):
    _teacher(client, db)
    keys = client.get("/api/praesentation/ex-les3").json()["quiz_keys"]
    res = client.post(
        "/api/lehrkraft/quiz", json={"title": "Aus der Präsentation", "question_keys": keys}
    )
    assert res.status_code == 201, res.text


def test_learner_cannot_see_solutions(client, seeded):
    login_as(client)
    assert client.get("/api/praesentation/ex-les3").status_code == 403


def test_unknown_task_404(client, db, seeded):
    _teacher(client, db)
    assert client.get("/api/praesentation/gibt-es-nicht").status_code == 404
