"""P24-T02 (A6): seviye testi ve anlatımlar için demo verisi."""

from app.auth import service as auth_service
from app.erklaerungen.demo_data import seed_demo as seed_erklaerungen
from app.placement.demo_data import seed_demo as seed_placement


def test_seed_demo_fills_deniz_and_leaves_lena_empty(client, db):
    lena = auth_service.register(db, "lena.demo@example.de", "demo-passwort-1", "Lena")
    deniz = auth_service.register(db, "deniz.demo@example.de", "demo-passwort-2", "Deniz")
    users = {"lernende": lena, "fortgeschritten": deniz}

    assert seed_placement(db, users) == {"placement_attempts": 1, "level": "B2"}
    assert seed_erklaerungen(db, users) == {"erklaerung_views": 3}
    db.refresh(deniz)
    db.refresh(lena)
    assert (deniz.level, deniz.level_source) == ("B2", "placement")
    assert lena.level is None

    # Deniz'in listesi dolu, sonuç API'den okunabiliyor
    res = client.post(
        "/api/auth/login", json={"email": "deniz.demo@example.de", "password": "demo-passwort-2"}
    )
    assert res.status_code == 200
    listed = {i["id"]: i for i in client.get("/api/erklaerungen").json()}
    assert listed["konnektoren"]["check_correct"] == 4
    assert listed["grafik-beschreiben"]["viewed"] is True
    assert listed["grafik-beschreiben"]["check_total"] is None


def test_seed_demo_without_users_does_nothing(db):
    assert seed_placement(db, {}) == {"placement_attempts": 0}
    assert seed_erklaerungen(db, {}) == {"erklaerung_views": 0}
