"""P08-T02: sınıflar, katılım kodu, üyelik."""

import pytest
from fastapi.testclient import TestClient

from app.classes import create_teacher as ct
from app.classes.service import CODE_ALPHABET, normalize_code
from app.main import app
from tests.conftest import login_as

PW = "geheim-123"


def _teacher_client(db, email="weber@example.de", name="Frau Weber") -> TestClient:
    ct.ensure_teacher(db, email, name, PW)
    c = TestClient(app)
    assert c.post("/api/auth/login", json={"email": email, "password": PW}).status_code == 200
    return c


def _student_client(email="lena@example.de", name="Lena") -> TestClient:
    c = TestClient(app)
    login_as(c, email, name)
    return c


@pytest.fixture
def teacher(db):
    return _teacher_client(db)


def _new_class(teacher, name="TestDaF-Kurs B2"):
    res = teacher.post("/api/lehrkraft/klassen", json={"name": name})
    assert res.status_code == 201, res.text
    return res.json()


def test_create_class_has_valid_code(teacher):
    klass = _new_class(teacher)
    assert klass["name"] == "TestDaF-Kurs B2" and klass["member_count"] == 0
    code = klass["join_code"]
    assert len(code) == 6 and all(ch in CODE_ALPHABET for ch in code)
    listed = teacher.get("/api/lehrkraft/klassen").json()
    assert [k["id"] for k in listed] == [klass["id"]]


def test_name_is_required(teacher):
    assert teacher.post("/api/lehrkraft/klassen", json={"name": "   "}).status_code == 422


def test_student_joins_with_code_and_sees_class(teacher):
    klass = _new_class(teacher)
    lena = _student_client()
    # Küçük harf, boşluk ve tire önemsiz
    messy = f" {klass['join_code'][:3].lower()}-{klass['join_code'][3:]} "
    res = lena.post("/api/klassen/beitreten", json={"code": messy})
    assert res.status_code == 200
    assert res.json() == {
        "id": klass["id"],
        "name": "TestDaF-Kurs B2",
        "teacher_name": "Frau Weber",
    }
    assert lena.get("/api/klassen").json()[0]["name"] == "TestDaF-Kurs B2"
    assert "join_code" not in lena.get("/api/klassen").json()[0]

    detail = teacher.get(f"/api/lehrkraft/klassen/{klass['id']}").json()
    assert detail["member_count"] == 1 and detail["members"][0]["display_name"] == "Lena"


def test_invalid_code(teacher):
    _new_class(teacher)
    lena = _student_client()
    for code in ["XXXXXX", "ABC", ""]:
        res = lena.post("/api/klassen/beitreten", json={"code": code or " "})
        assert res.status_code == 404, code
        assert res.json()["error"]["code"] == "CLASS_CODE_INVALID"


def test_second_join_is_rejected(teacher):
    code = _new_class(teacher)["join_code"]
    lena = _student_client()
    assert lena.post("/api/klassen/beitreten", json={"code": code}).status_code == 200
    res = lena.post("/api/klassen/beitreten", json={"code": code})
    assert res.status_code == 409 and res.json()["error"]["code"] == "ALREADY_MEMBER"


def test_teacher_cannot_join_own_class(teacher):
    code = _new_class(teacher)["join_code"]
    res = teacher.post("/api/klassen/beitreten", json={"code": code})
    assert res.status_code == 409 and res.json()["error"]["code"] == "OWN_CLASS"


def test_other_teachers_class_is_forbidden(db, teacher):
    klass = _new_class(teacher)
    other = _teacher_client(db, "mueller@example.de", "Herr Müller")
    base = f"/api/lehrkraft/klassen/{klass['id']}"
    assert other.get(base).status_code == 403
    assert other.patch(base, json={"name": "X"}).status_code == 403
    assert other.post(f"{base}/code").status_code == 403
    assert other.delete(base).status_code == 403
    assert other.get("/api/lehrkraft/klassen").json() == []


def test_student_cannot_use_teacher_endpoints(teacher):
    klass = _new_class(teacher)
    lena = _student_client()
    assert lena.get("/api/lehrkraft/klassen").status_code == 403
    assert lena.post("/api/lehrkraft/klassen", json={"name": "X"}).status_code == 403
    assert lena.get(f"/api/lehrkraft/klassen/{klass['id']}").status_code == 403


def test_unknown_class_is_404(teacher):
    res = teacher.get("/api/lehrkraft/klassen/00000000-0000-0000-0000-000000000000")
    assert res.status_code == 404


def test_regenerate_code_invalidates_old_code_keeps_members(teacher):
    klass = _new_class(teacher)
    old = klass["join_code"]
    lena = _student_client()
    lena.post("/api/klassen/beitreten", json={"code": old})
    new = teacher.post(f"/api/lehrkraft/klassen/{klass['id']}/code").json()
    assert new["join_code"] != old and new["member_count"] == 1
    max_ = _student_client("max@example.de", "Max")
    assert max_.post("/api/klassen/beitreten", json={"code": old}).status_code == 404
    assert max_.post("/api/klassen/beitreten", json={"code": new["join_code"]}).status_code == 200


def test_rename_remove_member_delete(teacher):
    klass = _new_class(teacher)
    lena = _student_client()
    lena_id = lena.get("/api/auth/me").json()["id"]
    lena.post("/api/klassen/beitreten", json={"code": klass["join_code"]})
    base = f"/api/lehrkraft/klassen/{klass['id']}"

    assert teacher.patch(base, json={"name": "Kurs C1"}).json()["name"] == "Kurs C1"
    assert teacher.delete(f"{base}/mitglieder/{lena_id}").status_code == 204
    assert lena.get("/api/klassen").json() == []
    assert teacher.delete(f"{base}/mitglieder/{lena_id}").status_code == 404
    assert teacher.delete(base).status_code == 204
    assert teacher.get(base).status_code == 404


def test_normalize_code():
    assert normalize_code(" ab c-12 3 ") == "ABC123"
