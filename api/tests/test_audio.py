"""Ses oynatıcının sunucu tarafı (P03-T03): medya servisi, tek dinleme, transkript."""

from tests.conftest import login_as

TASK = "ex-audio"


def _exam(client, task_id=TASK):
    return client.post("/api/attempts", json={"task_id": task_id, "mode": "exam"})


def test_task_exposes_media_url_and_timing_but_no_transcript(user_client):
    task = user_client.get(f"/api/tasks/{TASK}").json()
    s = task["stimulus"][0]
    assert s["kind"] == "audio" and s["src"] == "/media/audio/ex-audio.mp3"
    assert "transcript" not in s
    assert task["timing"]["preview_seconds"] == 30
    assert task["timing"]["review_seconds"] == 20


def test_media_is_served_with_range_support(client):
    full = client.get("/media/audio/ex-audio.mp3")
    assert full.status_code == 200 and full.headers["content-type"] == "audio/mpeg"
    part = client.get("/media/audio/ex-audio.mp3", headers={"Range": "bytes=0-99"})
    assert part.status_code == 206 and len(part.content) == 100
    assert client.get("/media/audio/gibt-es-nicht.mp3").status_code == 404
    assert client.get("/media/../.env").status_code == 404


def test_media_hides_scenario_sources(client):
    """P03-T04: _sources/ transkriptleri içerir; sınav kilidini atlatmamak için servis edilmez."""
    assert client.get("/media/_sources/ex-audio.yaml").status_code == 404
    assert client.get("/media/audio/tts-manifest.json").status_code == 200


def test_exam_attempt_is_resumed_and_audio_played_once(user_client):
    first = _exam(user_client)
    assert first.status_code == 201
    att = first.json()
    assert att["mode"] == "exam" and att["audio_played_at"] == {}

    url = f"/api/attempts/{att['id']}/audio/s1/played"
    played = user_client.post(url).json()["audio_played_at"]["s1"]

    # Sayfa yenilendi: aynı deneme döner, ilk çalınma zamanı değişmez.
    again = _exam(user_client)
    assert again.status_code == 200
    assert again.json()["id"] == att["id"]
    assert again.json()["audio_played_at"]["s1"] == played
    assert user_client.post(url).json()["audio_played_at"]["s1"] == played


def test_practice_attempts_are_never_resumed(user_client):
    a = user_client.post("/api/attempts", json={"task_id": TASK}).json()
    b = user_client.post("/api/attempts", json={"task_id": TASK}).json()
    assert a["id"] != b["id"] and a["mode"] == "practice"


def test_new_exam_attempt_after_submit(user_client):
    att = _exam(user_client).json()
    res = user_client.post(f"/api/attempts/{att['id']}/submit", json={"responses": {"i1": "b"}})
    body = res.json()
    # Sınav modunda çözüm ve açıklama gösterilmez.
    assert body["raw_score"] == 1 and body["items"][0]["solution"] is None
    assert user_client.post(f"/api/attempts/{att['id']}/audio/s1/played").status_code == 409
    assert _exam(user_client).json()["id"] != att["id"]


def test_played_rejects_unknown_stimulus_and_foreign_attempt(client, seeded):
    login_as(client, "a@example.de", "A")
    att = _exam(client).json()
    assert client.post(f"/api/attempts/{att['id']}/audio/s9/played").status_code == 404
    text_task = client.post("/api/attempts", json={"task_id": "ex-single-choice"}).json()
    assert client.post(f"/api/attempts/{text_task['id']}/audio/s1/played").status_code == 404

    client.post("/api/auth/logout")
    login_as(client, "b@example.de", "B")
    res = client.post(f"/api/attempts/{att['id']}/audio/s1/played")
    assert res.status_code == 404 and res.json()["error"]["code"] == "ATTEMPT_NOT_FOUND"


def test_transcript_in_practice_and_locked_during_exam(user_client):
    res = user_client.get(f"/api/tasks/{TASK}/transcripts")
    assert res.status_code == 200
    items = res.json()["items"]
    assert items[0]["stimulus_id"] == "s1" and "Portal" in items[0]["transcript"]

    att = _exam(user_client).json()
    locked = user_client.get(f"/api/tasks/{TASK}/transcripts")
    assert locked.status_code == 403 and locked.json()["error"]["code"] == "TRANSCRIPT_LOCKED"

    user_client.post(f"/api/attempts/{att['id']}/submit", json={"responses": {}})
    assert user_client.get(f"/api/tasks/{TASK}/transcripts").status_code == 200


def test_transcripts_need_login(client, seeded):
    assert client.get(f"/api/tasks/{TASK}/transcripts").status_code == 401
