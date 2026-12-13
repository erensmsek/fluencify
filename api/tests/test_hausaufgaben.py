"""P08-T03: ödevler (backend) — oluşturma, görünürlük, durum, denemenin ödeve bağlanması."""

import uuid
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import update

from app.attempts.models import Attempt
from app.classes import create_teacher as ct
from app.classes.models import Assignment
from app.exams.models import ExamSession
from app.main import app
from tests.conftest import login_as

PW = "geheim-123"
TASK = "ex-single-choice"


def _client_teacher(db, email="weber@example.de"):
    ct.ensure_teacher(db, email, "Frau Weber", PW)
    c = TestClient(app)
    c.post("/api/auth/login", json={"email": email, "password": PW})
    return c


def _client_student(email="lena@example.de", name="Lena"):
    c = TestClient(app)
    login_as(c, email, name)
    return c


@pytest.fixture
def setup(db, seeded):
    teacher = _client_teacher(db)
    klass = teacher.post("/api/lehrkraft/klassen", json={"name": "Kurs B2"}).json()
    lena = _client_student()
    lena.post("/api/klassen/beitreten", json={"code": klass["join_code"]})
    return teacher, klass, lena


def _assign(teacher, klass, **body):
    body.setdefault("task_id", TASK)
    res = teacher.post(f"/api/lehrkraft/klassen/{klass['id']}/hausaufgaben", json=body)
    assert res.status_code == 201, res.text
    return res.json()


def _submit(client, task_id=TASK, mode="practice"):
    att = client.post("/api/attempts", json={"task_id": task_id, "mode": mode}).json()
    res = client.post(f"/api/attempts/{att['id']}/submit", json={"responses": {}})
    assert res.status_code == 200, res.text
    return att["id"]


def test_create_assignment_defaults(setup):
    teacher, klass, _ = setup
    a = _assign(teacher, klass)
    assert a["title"] and a["mode"] == "practice" and a["due_at"] is None
    assert a["target"]["kind"] == "task" and a["target"]["id"] == TASK
    assert a["done_count"] == 0 and a["member_count"] == 1
    listed = teacher.get(f"/api/lehrkraft/klassen/{klass['id']}/hausaufgaben").json()
    assert [x["id"] for x in listed] == [a["id"]]


@pytest.mark.parametrize(
    ("body", "status", "code"),
    [
        ({"task_id": None}, 422, "ASSIGNMENT_TARGET"),
        ({"task_id": TASK, "exam_set_id": "ex-kurz-sim"}, 422, "ASSIGNMENT_TARGET"),
        ({"task_id": "gibt-es-nicht"}, 404, "TASK_NOT_FOUND"),
        ({"task_id": None, "exam_set_id": "gibt-es-nicht"}, 404, "EXAM_SET_NOT_FOUND"),
        ({"due_at": "2020-01-01T10:00:00+00:00"}, 422, "DUE_IN_PAST"),
    ],
)
def test_invalid_assignment(setup, body, status, code):
    teacher, klass, _ = setup
    body = {"task_id": TASK, **body}
    res = teacher.post(f"/api/lehrkraft/klassen/{klass['id']}/hausaufgaben", json=body)
    assert res.status_code == status and res.json()["error"]["code"] == code


def test_exam_set_assignment_is_always_exam_mode(setup):
    teacher, klass, _ = setup
    a = _assign(teacher, klass, task_id=None, exam_set_id="ex-kurz-sim", mode="practice")
    assert a["mode"] == "exam" and a["target"]["kind"] == "exam_set"


def test_student_sees_only_own_class_assignments(db, setup):
    teacher, klass, lena = setup
    _assign(teacher, klass, title="Lesen bis Freitag")
    other = _client_student("max@example.de", "Max")  # kein Mitglied
    assert other.get("/api/hausaufgaben").json() == []
    mine = lena.get("/api/hausaufgaben").json()
    assert len(mine) == 1
    assert mine[0]["title"] == "Lesen bis Freitag" and mine[0]["class_name"] == "Kurs B2"
    assert mine[0]["status"] == "offen" and mine[0]["submitted_at"] is None


def test_submission_completes_and_links_attempt(db, setup):
    teacher, klass, lena = setup
    # Ödevden ÖNCE teslim edilen deneme sayılmaz
    old_attempt = _submit(lena)
    a = _assign(teacher, klass, due_at=(datetime.now(UTC) + timedelta(days=2)).isoformat())
    assert lena.get("/api/hausaufgaben").json()[0]["status"] == "offen"

    attempt_id = _submit(lena)
    mine = lena.get("/api/hausaufgaben").json()[0]
    assert mine["status"] == "erledigt" and mine["submitted_at"]
    db.expire_all()
    assert db.get(Attempt, uuid.UUID(attempt_id)).assignment_id == uuid.UUID(a["id"])
    assert db.get(Attempt, uuid.UUID(old_attempt)).assignment_id is None
    listed = teacher.get(f"/api/lehrkraft/klassen/{klass['id']}/hausaufgaben").json()[0]
    assert listed["done_count"] == 1


def test_late_submission_is_verspaetet_and_missing_is_ueberfaellig(db, setup):
    teacher, klass, lena = setup
    a = _assign(teacher, klass, due_at=(datetime.now(UTC) + timedelta(hours=1)).isoformat())
    # Son tarih geçti (zamanı ileri saramadığımız için tarihi geriye çekiyoruz)
    db.execute(
        update(Assignment)
        .where(Assignment.id == uuid.UUID(a["id"]))
        .values(due_at=datetime.now(UTC) - timedelta(minutes=1))
    )
    db.commit()
    assert lena.get("/api/hausaufgaben").json()[0]["status"] == "ueberfaellig"
    _submit(lena)
    assert lena.get("/api/hausaufgaben").json()[0]["status"] == "verspaetet"


def test_exam_mode_assignment_needs_exam_attempt(setup):
    teacher, klass, lena = setup
    _assign(teacher, klass, mode="exam")
    _submit(lena, mode="practice")
    assert lena.get("/api/hausaufgaben").json()[0]["status"] == "offen"
    _submit(lena, mode="exam")
    assert lena.get("/api/hausaufgaben").json()[0]["status"] == "erledigt"


def test_attempt_counts_for_only_one_assignment(setup):
    teacher, klass, lena = setup
    _assign(teacher, klass, title="A")
    lena.get("/api/hausaufgaben")
    _submit(lena)
    lena.get("/api/hausaufgaben")  # deneme A'ya bağlanır
    _assign(teacher, klass, title="B")  # aynı görev, sonra verilmiş
    states = {x["title"]: x["status"] for x in lena.get("/api/hausaufgaben").json()}
    assert states == {"A": "erledigt", "B": "offen"}


def test_finished_exam_session_completes_exam_set_assignment(db, setup):
    teacher, klass, lena = setup
    _assign(teacher, klass, task_id=None, exam_set_id="ex-kurz-sim")
    user_id = uuid.UUID(lena.get("/api/auth/me").json()["id"])
    db.add(
        ExamSession(
            user_id=user_id,
            exam_set_id="ex-kurz-sim",
            status="finished",
            task_ids=["ex-les1"],
            finished_at=datetime.now(UTC),
            raw_score=3,
            max_score=5,
        )
    )
    db.commit()
    assert lena.get("/api/hausaufgaben").json()[0]["status"] == "erledigt"


def test_teacher_access_rules(db, setup):
    teacher, klass, lena = setup
    a = _assign(teacher, klass)
    other = _client_teacher(db, "mueller@example.de")
    assert other.get(f"/api/lehrkraft/klassen/{klass['id']}/hausaufgaben").status_code == 403
    assert other.delete(f"/api/lehrkraft/hausaufgaben/{a['id']}").status_code == 403
    assert (
        lena.post(
            f"/api/lehrkraft/klassen/{klass['id']}/hausaufgaben", json={"task_id": TASK}
        ).status_code
        == 403
    )


def test_delete_assignment_keeps_attempts(db, setup):
    teacher, klass, lena = setup
    a = _assign(teacher, klass)
    attempt_id = _submit(lena)
    lena.get("/api/hausaufgaben")
    assert teacher.delete(f"/api/lehrkraft/hausaufgaben/{a['id']}").status_code == 204
    assert lena.get("/api/hausaufgaben").json() == []
    db.expire_all()
    att = db.get(Attempt, uuid.UUID(attempt_id))
    assert att is not None and att.assignment_id is None


def test_writing_submission_completes_assignment_with_ki_score(db, setup):
    """Yazma görevinde deneme 'submitted' olmaz; teslim submissions kaydıdır."""
    from app.submissions.models import Feedback, Submission

    teacher, klass, lena = setup
    _assign(teacher, klass, task_id="ex-sch2")
    att = lena.post("/api/attempts", json={"task_id": "ex-sch2"}).json()
    assert lena.get("/api/hausaufgaben").json()[0]["status"] == "offen"
    db.commit()  # kurulumdan kalan açık işlemi kapat: now() işlem başlangıcını döndürür
    sub = Submission(
        attempt_id=uuid.UUID(att["id"]), kind="writing", text="Ein kurzer Text.", status="done"
    )
    db.add(sub)
    db.flush()
    db.add(Feedback(submission_id=sub.id, score=4, criteria={}))
    db.commit()
    assert lena.get("/api/hausaufgaben").json()[0]["status"] == "erledigt"
    db.expire_all()
    assert db.get(Attempt, uuid.UUID(att["id"])).assignment_id is not None


# ----------------------------------------------------------------------------- P08-T05: sonuç tablosu


def _submit_with(client, responses, task_id=TASK):
    att = client.post("/api/attempts", json={"task_id": task_id}).json()
    client.post(f"/api/attempts/{att['id']}/submit", json={"responses": responses})
    return att["id"]


def test_results_table_for_class_of_three(db, setup):
    teacher, klass, lena = setup
    max_ = _client_student("max@example.de", "Max")
    ayse = _client_student("ayse@example.de", "Ayşe")
    for c in (max_, ayse):
        c.post("/api/klassen/beitreten", json={"code": klass["join_code"]})
    a = _assign(teacher, klass)

    _submit_with(lena, {"i1": "b", "i2": "a", "i3": "c"})  # hepsi doğru
    _submit_with(max_, {"i1": "b", "i2": "b", "i3": "a"})  # 1/3
    # Ayşe teslim etmedi

    res = teacher.get(f"/api/lehrkraft/hausaufgaben/{a['id']}/ergebnisse")
    assert res.status_code == 200
    body = res.json()
    rows = {r["display_name"]: r for r in body["rows"]}
    assert set(rows) == {"Lena", "Max", "Ayşe"}
    assert rows["Lena"]["status"] == "erledigt" and rows["Lena"]["percent"] == 100.0
    assert rows["Max"]["raw_score"] == 1 and rows["Max"]["max_score"] == 3
    assert rows["Ayşe"]["status"] == "offen" and rows["Ayşe"]["percent"] is None
    assert body["average_percent"] == pytest.approx((100 + 33.3) / 2, abs=0.1)
    assert body["assignment"]["done_count"] == 2 and body["assignment"]["member_count"] == 3
    hardest = body["hardest_items"]
    assert {h["item_id"] for h in hardest} == {"i2", "i3"}  # i1'i ikisi de bildi
    assert all(h["rate"] == 50.0 and h["total"] == 2 and h["prompt"] for h in hardest)


def test_result_detail_read_only(db, setup):
    teacher, klass, lena = setup
    a = _assign(teacher, klass)
    lena_id = lena.get("/api/auth/me").json()["id"]
    base = f"/api/lehrkraft/hausaufgaben/{a['id']}/ergebnisse/{lena_id}"
    empty = teacher.get(base).json()
    assert empty["status"] == "offen" and empty["attempts"] == []

    _submit_with(lena, {"i1": "b"})
    detail = teacher.get(base).json()
    assert detail["status"] == "erledigt" and len(detail["attempts"]) == 1
    items = detail["attempts"][0]["items"]
    assert items[0]["response"] == "b" and items[0]["is_correct"] is True
    assert items[0]["solution"] is not None  # öğretmen çözümü görür
    # Okunur metin: seçenek kimliği yerine seçenek metni, soru metni dolu
    shown = detail["anzeige"][detail["attempts"][0]["id"]]["i1"]
    assert shown["frage"] and shown["antwort"] and shown["antwort"] != "b"
    assert detail["titel"]["ex-single-choice"]

    stranger = _client_student("x@example.de", "X")
    sid = stranger.get("/api/auth/me").json()["id"]
    assert teacher.get(f"/api/lehrkraft/hausaufgaben/{a['id']}/ergebnisse/{sid}").status_code == 404
    other = _client_teacher(db, "mueller@example.de")
    assert other.get(f"/api/lehrkraft/hausaufgaben/{a['id']}/ergebnisse").status_code == 403
    assert other.get(base).status_code == 403
    assert lena.get(f"/api/lehrkraft/hausaufgaben/{a['id']}/ergebnisse").status_code == 403


def test_results_show_ki_score_for_writing(db, setup):
    from app.submissions.models import Feedback, Submission

    teacher, klass, lena = setup
    a = _assign(teacher, klass, task_id="ex-sch2")
    att = lena.post("/api/attempts", json={"task_id": "ex-sch2"}).json()
    db.commit()
    sub = Submission(
        attempt_id=uuid.UUID(att["id"]), kind="writing", text="Mein Text.", status="done"
    )
    db.add(sub)
    db.flush()
    db.add(Feedback(submission_id=sub.id, score=3, criteria={}, summary="Gute Struktur."))
    db.commit()
    row = teacher.get(f"/api/lehrkraft/hausaufgaben/{a['id']}/ergebnisse").json()["rows"][0]
    assert row["ki_score"] == 3 and row["percent"] == 60.0 and row["raw_score"] is None
    lena_id = lena.get("/api/auth/me").json()["id"]
    detail = teacher.get(f"/api/lehrkraft/hausaufgaben/{a['id']}/ergebnisse/{lena_id}").json()
    assert (
        detail["submission"]["text"] == "Mein Text."
        and detail["submission"]["feedback"]["score"] == 3
    )
