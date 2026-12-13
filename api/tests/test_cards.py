"""Karteikarten (P11-T01/T02 vitrini): YAML doğrulama, seed, API, Leitner kutuları."""

from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest
from sqlalchemy import select, text

from app.cards.models import Card, CardReview, Deck
from app.cards.schema import DeckSpec
from app.cards.seed import load_decks, seed_decks, sync_decks
from app.cards.srs import INTERVAL_DAYS, Result, next_state, streak
from app.core.db import engine
from tests.conftest import CONTENT_ROOT, login_as

DECKS_DIR = Path(CONTENT_ROOT) / "decks"


@pytest.fixture(autouse=True)
def _clean_decks():
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE decks RESTART IDENTITY CASCADE"))
    yield


@pytest.fixture
def decks(db):
    return sync_decks(db)


def _deck(**over) -> dict:
    data = {
        "id": "t-deck",
        "title": "Test",
        "level": "A1",
        "meta": {"author": "Test", "review_status": "format_reviewed"},
        "sections": [
            {
                "title": "S",
                "cards": [
                    {
                        "n": 1,
                        "word": "Tisch",
                        "article": "der",
                        "plural": "die Tische",
                        "pos": "Nomen",
                        "definition": "ein Möbelstück",
                    },
                    {"n": 2, "word": "wohnen", "pos": "Verb", "definition": "leben"},
                ],
            }
        ],
    }
    data.update(over)
    return data


# --- İçerik ---------------------------------------------------------------


def test_all_deck_files_are_valid():
    loaded = load_decks(DECKS_DIR)
    assert loaded.errors == []
    assert len(loaded.decks) >= 3
    for deck in loaded.decks:
        assert deck.card_count >= 10, deck.id


def test_noun_needs_article():
    data = _deck()
    data["sections"][0]["cards"][0]["article"] = "–"
    with pytest.raises(ValueError, match="Artikel"):
        DeckSpec.model_validate(data)


def test_duplicate_card_numbers_rejected():
    data = _deck()
    data["sections"][0]["cards"][1]["n"] = 1
    with pytest.raises(ValueError, match="doppelte"):
        DeckSpec.model_validate(data)


def test_seed_is_idempotent_and_skips_drafts(db):
    good = DeckSpec.model_validate(_deck())
    draft = DeckSpec.model_validate(
        _deck(id="t-draft", meta={"author": "T", "review_status": "draft"})
    )
    first = seed_decks(db, [good, draft])
    assert first["created"] == 1 and first["skipped_drafts"] == 1
    again = seed_decks(db, [good, draft])
    assert again["unchanged"] == 1 and again["created"] == 0
    assert db.get(Deck, "t-draft") is None
    assert db.get(Card, "t-deck-001").article == "der"


def test_removed_card_is_deactivated(db):
    seed_decks(db, [DeckSpec.model_validate(_deck())])
    data = _deck()
    data["sections"][0]["cards"].pop()
    seed_decks(db, [DeckSpec.model_validate(data)])
    db.expire_all()
    assert db.get(Card, "t-deck-002").active is False


# --- Leitner ---------------------------------------------------------------


def test_next_state():
    now = datetime(2026, 12, 14, 10, tzinfo=UTC)
    assert next_state(0, Result.GEWUSST, now) == (1, now + timedelta(days=1))
    assert next_state(2, Result.GEWUSST, now) == (3, now + timedelta(days=7))
    assert next_state(5, Result.GEWUSST, now) == (5, now + timedelta(days=INTERVAL_DAYS[5]))
    assert next_state(4, Result.NOCHMAL, now) == (0, now)


def test_streak():
    today = date(2026, 12, 14)
    days = {today - timedelta(days=i) for i in range(3)}
    assert streak(days, today) == 3
    # bugün henüz çalışılmadıysa dünden geriye sayılır
    assert streak({today - timedelta(days=1), today - timedelta(days=2)}, today) == 2
    assert streak({today - timedelta(days=3)}, today) == 0


# --- API --------------------------------------------------------------------


def test_requires_login(client):
    assert client.get("/api/cards/decks").status_code == 401


def test_list_and_detail(client, decks):
    login_as(client)
    res = client.get("/api/cards/decks")
    assert res.status_code == 200
    body = res.json()
    assert [d["level"] for d in body][0] == "A1"
    wohnen = next(d for d in body if d["id"] == "a1-wohnen")
    assert wohnen["stats"] == {"total": 25, "new": 25, "due": 0, "learned": 0}

    detail = client.get("/api/cards/decks/a1-wohnen").json()
    assert len(detail["cards"]) == 25
    assert detail["sections"][0]["title"] == "Räume und Gebäude"
    first = detail["cards"][0]
    assert (first["article"], first["word"], first["box"]) == ("die", "Wohnung", None)
    assert client.get("/api/cards/decks/gibt-es-nicht").status_code == 404


def test_review_flow(client, db, decks):
    login_as(client)
    session = client.get("/api/cards/decks/a1-wohnen/session?limit=5").json()
    assert [c["position"] for c in session] == [1, 2, 3, 4, 5]

    ok = client.post(f"/api/cards/{session[0]['id']}/review", json={"result": "gewusst"})
    assert ok.status_code == 200
    assert ok.json()["box"] == 1
    assert ok.json()["deck_stats"]["new"] == 24
    again = client.post(f"/api/cards/{session[1]['id']}/review", json={"result": "nochmal"})
    assert again.json()["box"] == 0
    assert again.json()["deck_stats"]["due"] == 1

    # "Nochmal" kartı hemen sırada, "Gewusst" kartı yarına kadar değil
    nxt = client.get("/api/cards/decks/a1-wohnen/session?limit=3").json()
    assert nxt[0]["id"] == session[1]["id"]
    assert session[0]["id"] not in [c["id"] for c in nxt]

    bad = client.post(f"/api/cards/{session[0]['id']}/review", json={"result": "vielleicht"})
    assert bad.status_code == 422
    assert client.post("/api/cards/nope/review", json={"result": "gewusst"}).status_code == 404

    summary = client.get("/api/cards/summary").json()
    assert summary["reviewed_today"] == 2
    assert summary["streak_days"] == 1
    assert summary["due_total"] == 1
    assert summary["suggested_deck"]["id"] == "a1-wohnen"


def test_due_card_comes_back(client, db, decks):
    user = login_as(client)
    client.post("/api/cards/a1-wohnen-001/review", json={"result": "gewusst"})
    review = db.scalar(select(CardReview).where(CardReview.card_id == "a1-wohnen-001"))
    review.due_at = datetime.now(UTC) - timedelta(minutes=1)
    db.commit()
    nxt = client.get("/api/cards/decks/a1-wohnen/session?limit=1").json()
    assert nxt[0]["id"] == "a1-wohnen-001"
    assert nxt[0]["box"] == 1
    assert user["email"] == "lena@example.de"


def test_summary_without_reviews(client, decks):
    login_as(client)
    s = client.get("/api/cards/summary").json()
    assert s["due_total"] == 0 and s["streak_days"] == 0 and s["new_total"] >= 75
    assert s["suggested_deck"]["level"] == "A1"


# --- Demo verisi (P24-T02) ----------------------------------------------------


def test_seed_demo_fills_deniz(client, db):
    from types import SimpleNamespace

    from app.auth.models import User
    from app.cards.demo_data import seed_demo

    login_as(client, "deniz@example.de", "Deniz")
    client.post("/api/auth/logout")
    login_as(client, "lena2@example.de", "Lena")
    deniz = db.scalar(select(User).where(User.email == "deniz@example.de"))
    lena = db.scalar(select(User).where(User.email == "lena2@example.de"))
    now = datetime.now(UTC)
    users = SimpleNamespace(lernende=lena, fortgeschritten=deniz, lehrkraft=None, now=now)

    out = seed_demo(db, users)
    db.commit()
    assert out["decks"] >= 3
    assert out["deniz"]["karten"] > 50
    assert out["deniz"]["faellig_heute"] > 0

    # Lena (giriş yapan) boş kalır
    s = client.get("/api/cards/summary").json()
    assert s["due_total"] == 0 and s["reviewed_today"] == 0

    client.post("/api/auth/logout")
    client.post("/api/auth/login", json={"email": "deniz@example.de", "password": "geheim123"})
    s = client.get("/api/cards/summary").json()
    assert s["streak_days"] == 5
    assert s["reviewed_today"] == 0
    assert s["due_total"] == out["deniz"]["faellig_heute"]
    assert s["learned_total"] > 0

    # Aynı tohum → aynı sonuç
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE card_reviews, card_review_log"))
    again = seed_demo(db, users)
    assert again["deniz"] == out["deniz"]
