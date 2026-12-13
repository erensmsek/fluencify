"""P16-T02: profilde TestDaF sürümü seçimi (users.exam_format)."""

from tests.test_auth import register


def test_new_user_defaults_to_digital(client):
    assert register(client).json()["exam_format"] == "digital"


def test_switch_to_papier_and_back(client):
    register(client)
    res = client.patch("/api/auth/me", json={"exam_format": "papier"})
    assert res.status_code == 200
    assert res.json()["exam_format"] == "papier"
    assert client.get("/api/auth/me").json()["exam_format"] == "papier"
    # Başka alan güncellenince seçim korunur.
    client.patch("/api/auth/me", json={"target_tdn": 4})
    assert client.get("/api/auth/me").json()["exam_format"] == "papier"
    assert (
        client.patch("/api/auth/me", json={"exam_format": "digital"}).json()["exam_format"]
        == "digital"
    )


def test_invalid_or_null_exam_format_rejected(client):
    register(client)
    for value in ("paper", "", None):
        res = client.patch("/api/auth/me", json={"exam_format": value})
        assert res.status_code == 422, (value, res.text)
    assert client.get("/api/auth/me").json()["exam_format"] == "digital"
