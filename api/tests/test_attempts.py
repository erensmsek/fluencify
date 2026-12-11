"""Deneme akışı (P02-T05): başlat → gönder → sonuç, geçmiş, yetki."""

from tests.conftest import login_as


def _start(client, task_id):
    res = client.post("/api/attempts", json={"task_id": task_id})
    assert res.status_code == 201, res.text
    return res.json()


def test_full_flow_with_solutions(user_client):
    att = _start(user_client, "ex-gap-select")
    assert att["status"] == "started"
    res = user_client.post(
        f"/api/attempts/{att['id']}/submit",
        json={"responses": {"i1": {"g1": "a", "g2": "b", "g3": "c", "g4": "a"}}},
    )
    assert res.status_code == 200
    body = res.json()
    assert (body["raw_score"], body["max_score"], body["status"]) == (3, 4, "submitted")
    item = body["items"][0]
    assert item["points"] == 3 and item["max_points"] == 4 and not item["is_correct"]
    assert item["solution"] == {"g1": "a", "g2": "b", "g3": "a", "g4": "a"}
    assert item["explanation"]

    again = user_client.get(f"/api/attempts/{att['id']}").json()
    assert again["raw_score"] == 3


def test_short_answer_umlaut_variant(user_client):
    att = _start(user_client, "ex-short-answer")
    body = user_client.post(
        f"/api/attempts/{att['id']}/submit",
        json={"responses": {"i1": "in der Cafeteria", "i2": "nur mit Karte", "i3": "ab 17. Juni"}},
    ).json()
    assert body["raw_score"] == 3


def test_empty_and_malformed_submission(user_client):
    att = _start(user_client, "ex-match")
    body = user_client.post(
        f"/api/attempts/{att['id']}/submit",
        json={"responses": {"i1": "kaputt", "unbekannt": 1}},
    ).json()
    assert body["raw_score"] == 0 and body["max_score"] == 4


def test_open_text_is_not_auto_scored(user_client):
    att = _start(user_client, "ex-open-text")
    body = user_client.post(
        f"/api/attempts/{att['id']}/submit", json={"responses": {"i1": "Mein Text"}}
    ).json()
    item = body["items"][0]
    assert item["auto_scored"] is False and item["response"] == "Mein Text"


def test_double_submit_is_409(user_client):
    att = _start(user_client, "ex-single-choice")
    url = f"/api/attempts/{att['id']}/submit"
    assert user_client.post(url, json={"responses": {}}).status_code == 200
    res = user_client.post(url, json={"responses": {}})
    assert res.status_code == 409
    assert res.json()["error"]["code"] == "ATTEMPT_ALREADY_SUBMITTED"


def test_unknown_task_and_mode(user_client):
    assert user_client.post("/api/attempts", json={"task_id": "nope"}).status_code == 404
    # exam P03-T03'ten beri desteklenir (tek görevlik sınav modu); assignment P08'de gelecek.
    res = user_client.post("/api/attempts", json={"task_id": "ex-order", "mode": "assignment"})
    assert res.status_code == 422


def test_other_users_attempt_is_404(client, seeded):
    login_as(client)
    att = _start(client, "ex-order")
    client.cookies.clear()
    login_as(client, email="max@example.de", name="Max")
    res = client.post(f"/api/attempts/{att['id']}/submit", json={"responses": {}})
    assert res.status_code == 404
    assert client.get(f"/api/attempts/{att['id']}").status_code == 404


def test_history_lists_recent_submitted(user_client):
    for task_id in [
        "ex-order",
        "ex-match",
        "ex-category",
        "ex-gap-select",
        "ex-text-select",
        "ex-single-choice",
    ]:
        att = _start(user_client, task_id)
        user_client.post(f"/api/attempts/{att['id']}/submit", json={"responses": {}})
    _start(user_client, "ex-speech")  # gönderilmedi: listede yok

    items = user_client.get("/api/attempts").json()["items"]
    assert len(items) == 5
    assert items[0]["task_id"] == "ex-single-choice"
    assert items[0]["task_title"]
    assert all(i["submitted_at"] for i in items)
    assert len(user_client.get("/api/attempts?limit=10").json()["items"]) == 6


def test_order_task_scores_per_sentence(user_client):
    att = _start(user_client, "ex-order")
    body = user_client.post(
        f"/api/attempts/{att['id']}/submit",
        json={"responses": {"i1": ["anrede", "problem", "bitte", "versuch", "gruss"]}},
    ).json()
    # 5 cümle = 5 puan; anrede, problem ve gruss doğru, bitte/versuch yer değiştirmiş → 3/5
    assert (body["raw_score"], body["max_score"]) == (3, 5)
