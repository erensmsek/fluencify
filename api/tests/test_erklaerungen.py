"""P22 konu anlatımları: içerik şeması, liste/filtre/arama, okundu bilgisi, mini kontrol."""

import pytest
from pydantic import ValidationError

from app.erklaerungen.content import Erklaerung, content_dir, get_all, get_one, load_all
from tests.conftest import login_as


def test_content_files_are_valid():
    docs = load_all(content_dir())
    assert {d.id for d in docs} >= {"konnektoren", "passiv", "grafik-beschreiben"}
    for d in docs:
        assert 3 <= len(d.check) <= 8
        assert d.meta.authors


def _minimal(**over):
    data = {
        "id": "test-doc",
        "title": "Test",
        "level": "B1",
        "category": "grammatik",
        "summary": "Kurz.",
        "blocks": [{"type": "text", "text": "Hallo"}],
        "check": [
            {
                "id": f"c{i}",
                "prompt": "?",
                "options": [{"id": "a", "text": "x"}, {"id": "b", "text": "y"}],
                "answer": "a",
                "explanation": "weil",
            }
            for i in range(3)
        ],
        "meta": {"authors": ["T"], "origin": "test", "review_status": "draft"},
    }
    data.update(over)
    return data


def test_schema_rejects_bad_blocks():
    Erklaerung.model_validate(_minimal())
    with pytest.raises(ValidationError):  # bilinmeyen blok türü
        Erklaerung.model_validate(_minimal(blocks=[{"type": "video", "text": "x"}]))
    with pytest.raises(ValidationError):  # vurgu cümlede yok
        Erklaerung.model_validate(
            _minimal(blocks=[{"type": "example", "text": "Ich gehe.", "highlight": ["weil"]}])
        )
    with pytest.raises(ValidationError):  # tablo satırı eksik hücre
        Erklaerung.model_validate(
            _minimal(blocks=[{"type": "table", "header": ["a", "b"], "rows": [["1"]]}])
        )
    bad_check = _minimal()
    bad_check["check"][0]["block"] = 5  # olmayan blok
    with pytest.raises(ValidationError):
        Erklaerung.model_validate(bad_check)


def test_list_filters_and_search(client):
    login_as(client)
    all_items = client.get("/api/erklaerungen").json()
    assert len(all_items) == len(get_all())
    assert [i["level"] for i in all_items] == sorted(
        (i["level"] for i in all_items), key=["A1", "A2", "B1", "B2", "C1"].index
    )

    b2 = client.get("/api/erklaerungen?level=B2").json()
    assert b2 and all(i["level"] == "B2" for i in b2)
    akad = client.get("/api/erklaerungen?category=akademisch").json()
    assert {i["id"] for i in akad} >= {"konnektoren", "grafik-beschreiben"}
    assert "passiv" not in {i["id"] for i in akad}

    found = client.get("/api/erklaerungen?q=WERDEN").json()  # büyük/küçük harf duyarsız
    assert [i["id"] for i in found] == ["passiv"]
    assert client.get("/api/erklaerungen?q=xyzxyz").json() == []

    assert client.get("/api/erklaerungen?level=D1").status_code == 422
    assert client.get("/api/erklaerungen?category=foo").status_code == 422


def test_detail_hides_answers_and_marks_viewed_per_user(client):
    login_as(client, email="anna@example.de", name="Anna")
    body = client.get("/api/erklaerungen/passiv").json()
    assert body["title"] and body["blocks"] and body["last_check"] is None
    assert all(set(c) == {"id", "prompt", "options"} for c in body["check"])
    assert "meta" not in body

    listed = {i["id"]: i for i in client.get("/api/erklaerungen").json()}
    assert listed["passiv"]["viewed"] is True
    assert listed["konnektoren"]["viewed"] is False

    client.post("/api/auth/logout")
    login_as(client, email="ben@example.de", name="Ben")
    listed = {i["id"]: i for i in client.get("/api/erklaerungen").json()}
    assert listed["passiv"]["viewed"] is False

    assert client.get("/api/erklaerungen/gibt-es-nicht").status_code == 404


def test_check_scores_and_stores_last_result(client):
    login_as(client)
    doc = get_one("konnektoren")
    answers = [
        {
            "item_id": c.id,
            "option_id": c.answer if i else next(o.id for o in c.options if o.id != c.answer),
        }
        for i, c in enumerate(doc.check)
    ]
    res = client.post("/api/erklaerungen/konnektoren/check", json={"answers": answers})
    assert res.status_code == 200
    body = res.json()
    assert body["total"] == len(doc.check) and body["correct"] == len(doc.check) - 1
    wrong = body["results"][0]
    assert wrong["correct"] is False and wrong["explanation"] and wrong["block"] is not None

    listed = {i["id"]: i for i in client.get("/api/erklaerungen").json()}
    assert listed["konnektoren"]["check_correct"] == len(doc.check) - 1
    detail = client.get("/api/erklaerungen/konnektoren").json()
    assert detail["last_check"] == {"correct": len(doc.check) - 1, "total": len(doc.check)}

    # eksik ve yabancı sorular
    part = client.post("/api/erklaerungen/konnektoren/check", json={"answers": answers[:1]})
    assert part.status_code == 422
    alien = client.post(
        "/api/erklaerungen/konnektoren/check",
        json={"answers": [{"item_id": "p1", "option_id": "a"}]},
    )
    assert alien.status_code == 422


def test_requires_login(client):
    assert client.get("/api/erklaerungen").status_code == 401
    assert client.get("/api/erklaerungen/passiv").status_code == 401
