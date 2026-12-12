from datetime import UTC, datetime, timedelta

from fastapi import Depends

from app.auth.deps import require_role
from app.auth.models import Role
from app.core.config import get_settings
from app.core.security import create_access_token
from app.main import app

COOKIE = get_settings().cookie_name
USER = {"email": "Anna@Example.de", "password": "geheim123", "display_name": "Anna"}


@app.get("/api/_test/nur-lehrkraft")
def _nur_lehrkraft(user=Depends(require_role(Role.LEHRKRAFT, Role.ADMIN))):
    return {"ok": True}


def register(client, **overrides):
    return client.post("/api/auth/register", json={**USER, **overrides})


def test_register_sets_cookie_and_defaults(client):
    res = register(client)
    assert res.status_code == 201
    body = res.json()
    assert body["email"] == "anna@example.de"  # küçük harfe çevrilir
    assert body["role"] == "lernende"
    assert "password_hash" not in body
    cookie = res.headers["set-cookie"]
    assert COOKIE in cookie
    assert "HttpOnly" in cookie
    assert "samesite=lax" in cookie.lower()


def test_register_duplicate_email_409(client):
    register(client)
    res = register(client, email="anna@example.de")
    assert res.status_code == 409
    assert res.json()["error"]["code"] == "EMAIL_TAKEN"


def test_register_validation_422(client):
    res = register(client, password="kurz", email="keine-mail")
    assert res.status_code == 422
    err = res.json()["error"]
    assert err["code"] == "VALIDATION_ERROR"
    fields = {d["field"] for d in err["details"]}
    assert {"email", "password"} <= fields


def test_login_and_me(client):
    register(client)
    client.cookies.clear()
    assert client.get("/api/auth/me").status_code == 401

    res = client.post("/api/auth/login", json={"email": USER["email"], "password": "geheim123"})
    assert res.status_code == 200
    me = client.get("/api/auth/me")
    assert me.status_code == 200
    assert me.json()["display_name"] == "Anna"


def test_login_wrong_password_401(client):
    register(client)
    res = client.post("/api/auth/login", json={"email": USER["email"], "password": "falsch!!"})
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "INVALID_CREDENTIALS"


def test_login_unknown_email_401(client):
    res = client.post("/api/auth/login", json={"email": "x@example.de", "password": "egal1234"})
    assert res.status_code == 401


def test_lock_after_five_failures_423(client):
    register(client)
    client.cookies.clear()
    wrong = {"email": USER["email"], "password": "falsch!!"}
    for _ in range(4):
        assert client.post("/api/auth/login", json=wrong).status_code == 401
    res = client.post("/api/auth/login", json=wrong)
    assert res.status_code == 423
    assert res.json()["error"]["code"] == "ACCOUNT_LOCKED"
    # Doğru şifre de kilit süresince reddedilir.
    ok = {"email": USER["email"], "password": "geheim123"}
    assert client.post("/api/auth/login", json=ok).status_code == 423


def test_lock_expires(client, db):
    from app.auth.service import get_user_by_email

    register(client)
    user = get_user_by_email(db, "anna@example.de")
    user.locked_until = datetime.now(UTC) - timedelta(seconds=1)
    db.commit()
    ok = {"email": USER["email"], "password": "geheim123"}
    assert client.post("/api/auth/login", json=ok).status_code == 200


def test_expired_token_401(client):
    user_id = register(client).json()["id"]
    old = datetime.now(UTC) - timedelta(minutes=get_settings().jwt_ttl_minutes + 1)
    client.cookies.set(COOKIE, create_access_token(user_id, "lernende", now=old))
    res = client.get("/api/auth/me")
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "TOKEN_EXPIRED"


def test_garbage_token_401(client):
    client.cookies.set(COOKIE, "kein.gueltiges.token")
    assert client.get("/api/auth/me").status_code == 401


def test_bearer_header_accepted(client):
    user_id = register(client).json()["id"]
    client.cookies.clear()
    token = create_access_token(user_id, "lernende")
    res = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200


def test_logout_clears_cookie(client):
    register(client)
    res = client.post("/api/auth/logout")
    assert res.status_code == 204
    assert client.get("/api/auth/me").status_code == 401


def test_require_role_403_for_lernende(client):
    register(client)
    res = client.get("/api/_test/nur-lehrkraft")
    assert res.status_code == 403
    assert res.json()["error"]["code"] == "FORBIDDEN"


def test_require_role_allows_lehrkraft(client, db):
    from app.auth.service import get_user_by_email

    register(client)
    user = get_user_by_email(db, "anna@example.de")
    user.role = Role.LEHRKRAFT
    db.commit()
    assert client.get("/api/_test/nur-lehrkraft").status_code == 200


# --------------------------------------------------------------------------- profil (P06-T07)


def test_profile_update_saves_goals(client):
    register(client)
    exam = (datetime.now(UTC).date() + timedelta(days=40)).isoformat()
    res = client.patch(
        "/api/auth/me",
        json={
            "display_name": "  Anna B. ",
            "target_tdn": 4,
            "target_tdn_by_skill": {"schreiben": 5},
            "exam_date": exam,
            "self_level": "B2",
        },
    )
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["display_name"] == "Anna B."
    assert body["target_tdn"] == 4
    assert body["target_tdn_by_skill"] == {"schreiben": 5}
    assert body["exam_date"] == exam
    assert body["self_level"] == "B2"
    # Kalıcı mı?
    assert client.get("/api/auth/me").json()["target_tdn_by_skill"] == {"schreiben": 5}


def test_profile_update_partial_and_clear(client):
    register(client)
    client.patch(
        "/api/auth/me",
        json={"target_tdn": 5, "self_level": "C1", "target_tdn_by_skill": {"lesen": 3}},
    )
    res = client.patch("/api/auth/me", json={"self_level": None, "target_tdn_by_skill": {}})
    body = res.json()
    assert res.status_code == 200
    assert body["target_tdn"] == 5  # gönderilmedi, değişmedi
    assert body["self_level"] is None
    assert body["target_tdn_by_skill"] is None  # boş sözlük → temizlenir
    assert body["display_name"] == "Anna"


def test_profile_update_validation_422(client):
    register(client)
    yesterday = (datetime.now(UTC).date() - timedelta(days=1)).isoformat()
    far = (datetime.now(UTC).date() + timedelta(days=365 * 4)).isoformat()
    bad = [
        {"target_tdn": 6},
        {"target_tdn": 2},
        {"target_tdn_by_skill": {"wortschatz": 4}},
        {"target_tdn_by_skill": {"lesen": 7}},
        {"self_level": "C2"},
        {"display_name": "   "},
        {"display_name": None},
        {"exam_date": yesterday},
        {"exam_date": far},
        {"email": "x@example.de"},  # değiştirilemez alan
        {"role": "admin"},
    ]
    for payload in bad:
        res = client.patch("/api/auth/me", json=payload)
        assert res.status_code == 422, (payload, res.text)
    assert client.get("/api/auth/me").json()["role"] == "lernende"


def test_profile_update_requires_login_401(client):
    assert client.patch("/api/auth/me", json={"target_tdn": 4}).status_code == 401
