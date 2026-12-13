"""P12-T01: quiz tanımı — soru bankasından sorular, oluşturma, önizleme, erişim."""

import pytest
from fastapi.testclient import TestClient

from app.classes import create_teacher as ct
from app.main import app
from app.quiz.questions import _gap_prompt
from tests.conftest import login_as

PW = "geheim-123"


def _teacher(db, email="weber@example.de"):
    ct.ensure_teacher(db, email, "Frau Weber", PW)
    c = TestClient(app)
    c.post("/api/auth/login", json={"email": email, "password": PW})
    return c


@pytest.fixture
def teacher(db, seeded):
    return _teacher(db)


def test_candidates_include_single_choice_and_gaps(teacher):
    fragen = teacher.get("/api/lehrkraft/quiz/fragen").json()
    keys = {f["key"] for f in fragen}
    assert "ex-single-choice:i1" in keys
    gap = next(f for f in fragen if f["key"].startswith("ex-gap-select:") and f["gap_id"] == "g1")
    assert "____" in gap["prompt"] and "{{" not in gap["prompt"]
    assert {o["text"] for o in gap["options"]} >= {"weil", "denn"}
    assert all(f["answer"] in {o["id"] for o in f["options"]} for f in fragen)
    lesen = teacher.get("/api/lehrkraft/quiz/fragen", params={"skill": "lesen"}).json()
    assert lesen and all(f["skill"] == "lesen" for f in lesen)


def test_gap_prompt_only_sentence_with_gap():
    text = "Ich lerne, {{g1}} ich studieren will. {{g2}} ich Zeit habe, lese ich."
    assert _gap_prompt(text, "g2", {"g1": "weil", "g2": "Wenn"}) == "____ ich Zeit habe, lese ich."
    assert (
        _gap_prompt(text, "g1", {"g1": "weil", "g2": "Wenn"})
        == "Ich lerne, ____ ich studieren will."
    )


def test_create_preview_list_delete(teacher):
    keys = ["ex-single-choice:i1", "ex-gap-select:i1:g1", "ex-single-choice:i2"]
    res = teacher.post(
        "/api/lehrkraft/quiz",
        json={"title": "Wiederholung", "question_seconds": 15, "question_keys": keys},
    )
    assert res.status_code == 201, res.text
    quiz = res.json()
    assert [q["key"] for q in quiz["questions"]] == keys  # sıra korunur
    assert quiz["question_count"] == 3 and quiz["question_seconds"] == 15
    assert quiz["questions"][0]["answer"] == "b"

    assert teacher.get(f"/api/lehrkraft/quiz/{quiz['id']}").json()["title"] == "Wiederholung"
    assert [q["id"] for q in teacher.get("/api/lehrkraft/quiz").json()] == [quiz["id"]]
    assert teacher.delete(f"/api/lehrkraft/quiz/{quiz['id']}").status_code == 204
    assert teacher.get(f"/api/lehrkraft/quiz/{quiz['id']}").status_code == 404


@pytest.mark.parametrize(
    ("body", "status"),
    [
        ({"title": "X", "question_keys": ["gibt:es:nicht"]}, 422),
        ({"title": "X", "question_keys": []}, 422),
        ({"title": "X", "question_keys": ["ex-single-choice:i1", "ex-single-choice:i1"]}, 422),
        ({"title": "X", "question_seconds": 5, "question_keys": ["ex-single-choice:i1"]}, 422),
        ({"title": "X", "question_seconds": 61, "question_keys": ["ex-single-choice:i1"]}, 422),
        ({"title": "  ", "question_keys": ["ex-single-choice:i1"]}, 422),
    ],
)
def test_invalid_quiz(teacher, body, status):
    assert teacher.post("/api/lehrkraft/quiz", json=body).status_code == status


def test_access(db, teacher):
    quiz = teacher.post(
        "/api/lehrkraft/quiz", json={"title": "Q", "question_keys": ["ex-single-choice:i1"]}
    ).json()
    other = _teacher(db, "mueller@example.de")
    assert other.get(f"/api/lehrkraft/quiz/{quiz['id']}").status_code == 403
    assert other.delete(f"/api/lehrkraft/quiz/{quiz['id']}").status_code == 403
    assert other.get("/api/lehrkraft/quiz").json() == []
    student = TestClient(app)
    login_as(student, "lena@example.de", "Lena")
    assert student.get("/api/lehrkraft/quiz/fragen").status_code == 403
    assert student.get(f"/api/lehrkraft/quiz/{quiz['id']}").status_code == 403
