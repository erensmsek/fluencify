"""P08-T01: Lehrkraft rolü, öğretmen uç noktası, öğretmen hesabı açma betiği."""

import pytest

from app.auth.models import Role, User
from app.auth.service import get_user_by_email
from app.classes import create_teacher as ct
from tests.conftest import login_as

PASSWORT = "geheim-123"


def _login(client, email: str, password: str = PASSWORT):
    return client.post("/api/auth/login", json={"email": email, "password": password})


def test_registration_always_creates_learner(client):
    res = client.post(
        "/api/auth/register",
        json={
            "email": "x@example.de",
            "password": PASSWORT,
            "display_name": "X",
            "role": "lehrkraft",
        },
    )
    assert res.status_code == 201
    assert res.json()["role"] == "lernende"


def test_learner_gets_403_on_teacher_endpoints(client):
    login_as(client, "lena@example.de", "Lena")
    res = client.get("/api/lehrkraft/me")
    assert res.status_code == 403
    assert res.json()["error"]["code"] == "FORBIDDEN"


def test_teacher_endpoint_needs_login(client):
    assert client.get("/api/lehrkraft/me").status_code == 401


def test_create_teacher_and_login(client, db):
    user, status = ct.ensure_teacher(db, " Frau.Weber@Example.de ", "Frau Weber", PASSWORT)
    assert status == "angelegt" and user.role == Role.LEHRKRAFT
    assert user.email == "frau.weber@example.de"

    assert _login(client, "frau.weber@example.de").json()["role"] == "lehrkraft"
    me = client.get("/api/lehrkraft/me")
    assert me.status_code == 200
    assert me.json()["display_name"] == "Frau Weber"


def test_promote_existing_learner_keeps_password(client, db):
    login_as(client, "max@example.de", "Max")
    client.post("/api/auth/logout")
    _, status = ct.ensure_teacher(db, "max@example.de", None, None)
    assert status == "befoerdert"
    _, status = ct.ensure_teacher(db, "max@example.de", None, None)
    assert status == "unveraendert"
    # login_as kullanıcısının şifresi değişmedi: aynı şifreyle giriş yapılabiliyor
    me = client.post("/api/auth/login", json={"email": "max@example.de", "password": "geheim123"})
    assert me.status_code == 200 and me.json()["role"] == "lehrkraft"


def test_demote(client, db):
    ct.ensure_teacher(db, "t@example.de", "T", PASSWORT)
    ct.demote_teacher(db, "t@example.de")
    db.expire_all()
    assert get_user_by_email(db, "t@example.de").role == Role.LERNENDE
    _login(client, "t@example.de")
    assert client.get("/api/lehrkraft/me").status_code == 403


@pytest.mark.parametrize(
    ("name", "password", "msg"),
    [(None, PASSWORT, "--name"), ("T", None, "Passwort fehlt"), ("T", "kurz", "password")],
)
def test_new_teacher_validation(db, name, password, msg):
    with pytest.raises(ct.TeacherError, match=msg):
        ct.ensure_teacher(db, "neu@example.de", name, password)
    assert get_user_by_email(db, "neu@example.de") is None


def test_cli_with_password_env(monkeypatch, capsys, db):
    monkeypatch.setenv("TEST_LEHRKRAFT_PW", PASSWORT)
    code = ct.main(
        ["--email", "cli@example.de", "--name", "CLI", "--password-env", "TEST_LEHRKRAFT_PW"]
    )
    out = capsys.readouterr()
    assert code == 0 and "angelegt" in out.out
    assert PASSWORT not in out.out + out.err  # şifre ekrana yazılmaz
    db.expire_all()
    assert db.query(User).filter_by(email="cli@example.de").one().role == Role.LEHRKRAFT

    assert ct.main(["--email", "cli@example.de", "--demote"]) == 0
    assert ct.main(["--email", "yok@example.de", "--demote"]) == 1
