"""Katalog API'si (P02-T04): filtreler, ayrıntı, cevap sızıntısı yok."""

import json

import pytest

from tests.conftest import login_as


def test_tasks_require_login(client, seeded):
    assert client.get("/api/tasks").status_code == 401
    assert client.get("/api/tasks/ex-order").status_code == 401


def test_list_all_examples(user_client, seeded):
    body = user_client.get("/api/tasks").json()
    assert body["total"] == len(seeded.tasks)
    ids = {t["id"] for t in body["items"]}
    assert {"ex-order", "ex-match", "ex-short-answer"} <= ids
    first = body["items"][0]
    assert {"task_type_name", "max_score", "work_seconds", "last_attempt"} <= first.keys()
    assert first["last_attempt"] is None


@pytest.mark.parametrize(
    ("params", "check"),
    [
        ("skill=lesen", lambda t: t["skill"] == "lesen"),
        ("level=B1", lambda t: t["level"] == "B1"),
        ("task_type=GEN-ORDER", lambda t: t["task_type"] == "GEN-ORDER"),
        # GEN-* görevler sürümden bağımsız (exam_format = null) ve her iki filtrede de görünür.
        ("exam_format=papier", lambda t: t["exam_format"] in ("papier", None)),
    ],
)
def test_filters(user_client, params, check):
    items = user_client.get(f"/api/tasks?{params}").json()["items"]
    assert items
    assert all(check(t) for t in items)


def test_topic_filter_and_pagination(user_client, seeded):
    topic = next(iter(seeded.tasks.values())).topics[0]
    items = user_client.get(f"/api/tasks?topic={topic}").json()["items"]
    assert items and all(topic in t["topics"] for t in items)

    page = user_client.get("/api/tasks?limit=2&offset=1").json()
    assert len(page["items"]) == 2 and page["limit"] == 2 and page["offset"] == 1


def test_unknown_filter_value_is_422(user_client):
    assert user_client.get("/api/tasks?skill=tanzen").status_code == 422


def test_task_not_found(user_client):
    res = user_client.get("/api/tasks/gibt-es-nicht")
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "TASK_NOT_FOUND"


# Bu alanlar hiçbir zaman öğrenciye giden görev yanıtında olmamalı.
FORBIDDEN_KEYS = {
    "answer",
    "accepted",
    "keywords_all",
    "keywords_any",
    "explanation",
    "transcript",
    "meta",
}


def _all_keys(obj) -> set[str]:
    if isinstance(obj, dict):
        return set(obj) | {k for v in obj.values() for k in _all_keys(v)}
    if isinstance(obj, list):
        return {k for v in obj for k in _all_keys(v)}
    return set()


def test_no_answer_leak_for_any_example(user_client, seeded):
    for task_id, task in seeded.tasks.items():
        body = user_client.get(f"/api/tasks/{task_id}").json()
        leaked = _all_keys(body) & FORBIDDEN_KEYS
        assert not leaked, f"{task_id}: {leaked}"
        # Bir item'ın kabul edilen cevabı o item'ın kendi yanıtında metin olarak da geçmemeli.
        for item, out in zip(task.items, body["items"], strict=True):
            raw = json.dumps(out, ensure_ascii=False)
            for acc in getattr(item, "accepted", []):
                if len(acc) > 8:
                    assert acc not in raw, f"{task_id}/{item.id}: '{acc}'"


def test_order_parts_are_shuffled_and_stable(user_client, seeded):
    a = user_client.get("/api/tasks/ex-order").json()["items"][0]
    b = user_client.get("/api/tasks/ex-order").json()["items"][0]
    answer = seeded.tasks["ex-order"].items[0].answer
    shown = [p["id"] for p in a["parts"]]
    assert sorted(shown) == sorted(answer)
    # İyice karışık: hiçbir parça doğru yerde değil, hiçbir komşu ikili doğru sırada değil.
    assert all(s != t for s, t in zip(shown, answer, strict=True))
    pairs = set(zip(answer, answer[1:], strict=False))
    assert not any(p in pairs for p in zip(shown, shown[1:], strict=False))
    assert shown == [p["id"] for p in b["parts"]]  # her istekte aynı sıra


def test_item_types_have_max_points(user_client, seeded):
    for task_id in seeded.tasks:
        for item in user_client.get(f"/api/tasks/{task_id}").json()["items"]:
            assert "max_points" in item and "type" in item


def test_strategy_card(user_client):
    res = user_client.get("/api/strategies/GEN-READ")
    assert res.status_code == 200
    assert res.json()["schritte"]
    res = user_client.get("/api/strategies/LES-9")
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "STRATEGY_NOT_FOUND"


def test_last_attempt_shown_per_user(client, seeded):
    login_as(client)
    att = client.post("/api/attempts", json={"task_id": "ex-single-choice"}).json()
    client.post(f"/api/attempts/{att['id']}/submit", json={"responses": {}})
    items = {t["id"]: t for t in client.get("/api/tasks").json()["items"]}
    assert items["ex-single-choice"]["last_attempt"]["raw_score"] == 0

    client.cookies.clear()
    login_as(client, email="max@example.de", name="Max")
    items = {t["id"]: t for t in client.get("/api/tasks").json()["items"]}
    assert items["ex-single-choice"]["last_attempt"] is None
