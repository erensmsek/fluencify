"""P18 seviye testi: madde bankası, durma kuralı ve API (P18-T02/T03)."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.placement.bank import bank_path, get_bank, load_bank
from app.placement.engine import BlockResult, decide
from tests.conftest import login_as

ALL = ["A1", "A2", "B1", "B2", "C1"]


# --------------------------------------------------------------------------- madde bankası


def test_bank_is_valid_and_has_two_forms():
    bank = load_bank(bank_path())
    assert len(bank.items) >= 50
    assert bank.levels() == ALL
    for level in bank.levels():
        # iki form: her seviyede en az iki blokluk madde
        assert len(bank.items_for(level)) >= 2 * bank.block_size
    assert bank.first_level() == "A2"


# --------------------------------------------------------------------------- durma kuralı


def _b(level, correct, total=5):
    return BlockResult(level, correct, total)


@pytest.mark.parametrize(
    ("blocks", "expected"),
    [
        # 5 profil (tam banka A1–C1 varsayımıyla)
        ([_b("A2", 1), _b("A1", 1)], "A1"),  # A1: her iki blokta zayıf
        ([_b("A2", 2)], "A2"),  # A2: ortada → durur
        ([_b("A2", 4), _b("B1", 2)], "B1"),
        ([_b("A2", 5), _b("B1", 4), _b("B2", 2)], "B2"),
        ([_b("A2", 5), _b("B1", 5), _b("B2", 5), _b("C1", 4)], "C1"),
        # geri dönüş yok: B1 geçilemedi, A2 tekrar geçilse de A2'de durulur
        ([_b("A2", 1), _b("A1", 4)], "A1"),
        # blok sınırı: 4. blokta da ≥ %60 → o seviyede biter
        ([_b("A2", 3), _b("B1", 3), _b("B2", 3), _b("C1", 3)], "C1"),
    ],
)
def test_profiles_full_bank(blocks, expected):
    # Son blok hariç kararlar sıradaki bloğu göstermeli
    for i in range(1, len(blocks)):
        nxt = decide(blocks[:i], ALL)
        assert nxt.next_level == blocks[i].level, (i, nxt)
    final = decide(blocks, ALL)
    assert final.next_level is None
    assert final.result_level == expected
    assert final.ceiling_reached is False


def test_ceiling_when_bank_has_no_higher_level():
    d = decide([_b("A2", 5)], ["A1", "A2"])
    assert d.result_level == "A2" and d.ceiling_reached is True


def test_down_then_up_does_not_revisit():
    # A1 geçildi, ama A2 daha önce geçilemedi → A1'de durulur (A2'ye geri dönülmez)
    d = decide([_b("A2", 1), _b("A1", 5)], ["A1", "A2"])
    assert d.result_level == "A1" and d.next_level is None


def test_lowest_level_failed_stays_a1():
    d = decide([_b("A2", 0), _b("A1", 0)], ["A1", "A2"])
    assert d.result_level == "A1"


# --------------------------------------------------------------------------- API


def _answer_block(client, attempt_id, correct: bool):
    bank = get_bank()
    nxt = client.get(f"/api/placement/{attempt_id}/next").json()
    answers = []
    for item in nxt["items"]:
        full = bank.by_id(item["id"])
        wrong = next(o.id for o in full.options if o.id != full.answer)
        answers.append({"item_id": item["id"], "option_id": full.answer if correct else wrong})
    res = client.post(f"/api/placement/{attempt_id}/answers", json={"answers": answers})
    assert res.status_code == 200, res.text
    return res.json()


def test_start_hides_answers_and_resumes(client):
    login_as(client)
    res = client.post("/api/placement")
    assert res.status_code == 201
    attempt = res.json()
    assert attempt["status"] == "in_progress" and attempt["answered"] == 0

    nxt = client.get(f"/api/placement/{attempt['id']}/next").json()
    assert len(nxt["items"]) == 5
    assert all("answer" not in i and "level" not in i for i in nxt["items"])
    # ilk blok A2 maddelerinden
    assert all(get_bank().by_id(i["id"]).level == "A2" for i in nxt["items"])

    # bir cevap ver, testi yeniden "başlat" → aynı deneme, kalan maddelerle
    first = nxt["items"][0]
    client.post(
        f"/api/placement/{attempt['id']}/answers",
        json={"answers": [{"item_id": first["id"], "option_id": first["options"][0]["id"]}]},
    )
    again = client.post("/api/placement")
    assert again.status_code == 200 and again.json()["id"] == attempt["id"]
    rest = client.get(f"/api/placement/{attempt['id']}/next").json()
    assert rest["answered"] == 1 and len(rest["items"]) == 4


def test_strong_learner_climbs_to_c1_in_four_blocks(client):
    login_as(client)
    attempt_id = client.post("/api/placement").json()["id"]
    for _ in range(4):
        state = _answer_block(client, attempt_id, correct=True)
    assert state["status"] == "completed" and state["items"] == []
    assert state["answered"] == 20  # en fazla 4 blok × 5 madde

    result = client.post(f"/api/placement/{attempt_id}/finish")
    assert result.status_code == 200
    body = result.json()
    assert body["level"] == "C1" and body["ceiling_reached"] is False
    assert [b["level"] for b in body["blocks"]] == ["A2", "B1", "B2", "C1"]
    assert body["skills"] == [{"skill": "grammatik", "correct": 20, "total": 20}]

    # bitmiş teste cevap verilemez; finish tekrar çağrılabilir
    closed = client.post(
        f"/api/placement/{attempt_id}/answers",
        json={"answers": [{"item_id": "a2-s12", "option_id": "a"}]},
    )
    assert closed.status_code == 409
    assert client.post(f"/api/placement/{attempt_id}/finish").json()["level"] == "C1"


def test_finish_writes_user_level(client, db):
    from app.auth.models import User

    login_as(client, email="level@example.de")
    attempt_id = client.post("/api/placement").json()["id"]
    _answer_block(client, attempt_id, correct=False)
    _answer_block(client, attempt_id, correct=False)
    client.post(f"/api/placement/{attempt_id}/finish")
    user = db.query(User).filter_by(email="level@example.de").one()
    assert (user.level, user.level_source) == ("A1", "placement")


def test_weak_learner_goes_down_to_a1(client):
    login_as(client)
    attempt_id = client.post("/api/placement").json()["id"]
    state = _answer_block(client, attempt_id, correct=False)
    assert state["status"] == "in_progress" and state["block_index"] == 1
    assert all(get_bank().by_id(i["id"]).level == "A1" for i in state["items"])

    state = _answer_block(client, attempt_id, correct=False)
    assert state["status"] == "completed"
    body = client.post(f"/api/placement/{attempt_id}/finish").json()
    assert body["level"] == "A1" and body["ceiling_reached"] is False
    assert [b["level"] for b in body["blocks"]] == ["A2", "A1"]


def test_rules_and_ownership(client):
    login_as(client)
    attempt_id = client.post("/api/placement").json()["id"]

    # bitmeden sonuç yok
    assert client.post(f"/api/placement/{attempt_id}/finish").status_code == 409
    # geçerli blokta olmayan madde
    res = client.post(
        f"/api/placement/{attempt_id}/answers",
        json={"answers": [{"item_id": "a1-s01", "option_id": "a"}]},
    )
    assert res.status_code == 409
    # olmayan seçenek
    item = client.get(f"/api/placement/{attempt_id}/next").json()["items"][0]
    res = client.post(
        f"/api/placement/{attempt_id}/answers",
        json={"answers": [{"item_id": item["id"], "option_id": "zz"}]},
    )
    assert res.status_code == 422

    # başka kullanıcı bu denemeyi göremez
    with TestClient(app) as other:
        login_as(other, email="tom@example.de", name="Tom")
        assert other.get(f"/api/placement/{attempt_id}/next").status_code == 404


def test_requires_login(client):
    assert client.post("/api/placement").status_code == 401
