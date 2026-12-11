"""Konuşma gönderimi ve STT gateway (P05-T03).

Kabul (otomatik kısım): yükleme sınırları, STT sağlayıcı zinciri, NO_SPEECH, ve işlem bitince
ses dosyasının diskte kalmaması. Gerçek Groq/yerel model ölçümü: P05 devir notları.
"""

import os
import shutil
import subprocess
import time

import httpx
import pytest

from app.ai import stt_gateway
from app.ai.speech_metrics import Word
from app.core.config import Settings, get_settings
from app.submissions import queue, speaking
from app.submissions.models import Submission

needs_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg yok")

GERMAN = (
    "Ich finde, dass Studierende neben dem Studium arbeiten sollten, weil sie Erfahrung sammeln."
)


@pytest.fixture(autouse=True)
def _fake_evaluation(monkeypatch):
    """Worker testlerinde LLM/LanguageTool çağrılmaz (değerlendirme: test_speaking_pipeline)."""
    from app.ai.llm_gateway import LLMResult
    from app.ai.speaking_rubric import SPEAKING_CRITERIA
    from app.submissions import speaking_pipeline

    def llm(_messages, _schema, _kind):
        crit = {k: {"score": 3, "comment": "ok"} for k in SPEAKING_CRITERIA}
        return LLMResult({"score": 3, "summary": "ok", "criteria": crit}, "fake", "m", 1)

    monkeypatch.setattr(speaking_pipeline, "_default_llm", llm)
    monkeypatch.setattr(speaking_pipeline.languagetool, "check_text", lambda _t: [])


# --- STT gateway ---------------------------------------------------------------------


def _settings(**kw) -> Settings:
    base = {"groq_api_key": "k", "stt_local_url": "http://stt-local:9000/v1"}
    return Settings(**{**base, **kw})


def _verbose(text=GERMAN, with_words=True, prob=False):
    words = []
    for i, w in enumerate(text.split()):
        d = {"word": w, "start": i * 0.4, "end": i * 0.4 + 0.3}
        if prob:
            d["probability"] = 0.9
        words.append(d)
    return {
        "text": text,
        "duration": 6.5,
        "segments": [{"id": 0, "start": 0.0, "end": 6.0, "text": text}],
        **({"words": words} if with_words else {}),
    }


def test_configured_providers_skip_missing_keys():
    assert [p.name for p in stt_gateway.configured_providers(_settings())] == ["groq", "local"]
    assert [p.name for p in stt_gateway.configured_providers(_settings(groq_api_key=""))] == [
        "local"
    ]
    s = _settings(stt_provider_chain="local,groq", stt_local_url="")
    assert [p.name for p in stt_gateway.configured_providers(s)] == ["groq"]


def test_parse_verbose_json_words_and_segment_fallback():
    text, words, segments, duration = stt_gateway.parse_verbose_json(_verbose(prob=True))
    assert text == GERMAN and duration == 6.5 and len(segments) == 1
    assert words[0] == Word("Ich", 0.0, 0.3, 0.9)
    _, words2, _, _ = stt_gateway.parse_verbose_json(_verbose(with_words=False))
    assert len(words2) == len(GERMAN.split())
    assert words2[0].start == 0.0 and words2[-1].end == pytest.approx(6.0)


def test_transcribe_falls_back_to_local_and_sends_german_prompt(tmp_path):
    wav = tmp_path / "a.wav"
    wav.write_bytes(b"RIFF....")
    seen = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        if request.url.host == "api.groq.com":
            return httpx.Response(429, json={"error": "rate limit"})
        return httpx.Response(200, json=_verbose(prob=True))

    result = stt_gateway.transcribe(
        wav, settings=_settings(), transport=httpx.MockTransport(handler)
    )
    assert result.provider == "local" and result.model == "small"
    assert result.text == GERMAN
    assert result.words[0].probability == 0.9
    assert [r.url.host for r in seen] == ["api.groq.com", "stt-local"]
    body = seen[0].content.decode("latin-1")
    assert 'name="language"\r\n\r\nde' in body
    assert "timestamp_granularities[]" in body
    assert 'name="prompt"' in body and "Ähm".encode().decode("latin-1") in body
    assert seen[0].headers["authorization"] == "Bearer k"
    assert "authorization" not in seen[1].headers


def test_transcribe_raises_when_all_providers_fail(tmp_path):
    wav = tmp_path / "a.wav"
    wav.write_bytes(b"x")
    transport = httpx.MockTransport(lambda r: httpx.Response(503))
    with pytest.raises(stt_gateway.SttUnavailable, match="groq: HTTP 503; local: HTTP 503"):
        stt_gateway.transcribe(wav, settings=_settings(), transport=transport)
    with pytest.raises(stt_gateway.SttUnavailable, match="Kein STT-Anbieter"):
        stt_gateway.transcribe(wav, settings=_settings(groq_api_key="", stt_local_url=""))


# --- Yükleme -------------------------------------------------------------------------


@pytest.fixture
def speech_dir(tmp_path, monkeypatch):
    d = tmp_path / "speech"
    s = get_settings()
    monkeypatch.setattr(s, "speech_upload_dir", str(d))
    return d


def _make_audio(path, seconds=3.0, fmt="webm"):
    codec = ["-c:a", "libopus"] if fmt == "webm" else ["-c:a", "aac"]
    subprocess.run(
        ["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi",
         "-i", f"sine=frequency=220:duration={seconds}", *codec, str(path)],
        check=True,
    )  # fmt: skip
    return path.read_bytes()


@pytest.fixture(scope="module")
def webm(tmp_path_factory):
    if shutil.which("ffmpeg") is None:
        pytest.skip("ffmpeg yok")
    return _make_audio(tmp_path_factory.mktemp("a") / "a.webm")


def _attempt(client, task_id="ex-speech") -> str:
    res = client.post("/api/attempts", json={"task_id": task_id})
    assert res.status_code == 201, res.text
    return res.json()["id"]


def _upload(client, data, mime="audio/webm;codecs=opus", attempt_id=None, name="a.webm"):
    attempt_id = attempt_id or _attempt(client)
    return client.post(
        "/api/submissions/speaking",
        data={"attempt_id": attempt_id},
        files={"audio": (name, data, mime)},
    )


def _files(d):
    return sorted(p.name for p in d.iterdir()) if d.exists() else []


@needs_ffmpeg
def test_upload_queues_submission_and_stores_file(user_client, speech_dir, webm, db):
    attempt_id = _attempt(user_client)
    # Konuşma denemesi cevapsız kapatılabilir (arayüz gönderimden önce kapatır)
    assert (
        user_client.post(f"/api/attempts/{attempt_id}/submit", json={"responses": {}}).status_code
        == 200
    )
    res = _upload(user_client, webm, attempt_id=attempt_id)
    assert res.status_code == 202, res.text
    sub = db.get(Submission, res.json()["id"])
    assert sub.kind == "speaking" and sub.status == "queued"
    assert sub.duration_sec == pytest.approx(3.0, abs=0.2)
    assert _files(speech_dir) == [sub.audio_path]
    assert "/" not in sub.audio_path and sub.audio_path.endswith(".webm")
    # Aynı denemede ikinci gönderim beklerken reddedilir
    again = _upload(user_client, webm, attempt_id=attempt_id)
    assert again.status_code == 409


@needs_ffmpeg
def test_upload_mp4_from_safari(user_client, speech_dir, tmp_path):
    data = _make_audio(tmp_path / "s.m4a", seconds=2, fmt="mp4")
    res = _upload(user_client, data, mime="audio/mp4", name="aufnahme.m4a")
    assert res.status_code == 202, res.text
    assert _files(speech_dir)[0].endswith(".m4a")


@needs_ffmpeg
@pytest.mark.parametrize(
    ("setting", "value", "status", "code"),
    [
        ("speech_max_bytes", 1000, 413, "AUDIO_TOO_LARGE"),
        ("speech_max_seconds", 0.5, 422, "AUDIO_TOO_LONG"),
    ],
)
def test_upload_limits_leave_no_file(
    user_client, speech_dir, webm, monkeypatch, setting, value, status, code
):
    monkeypatch.setattr(get_settings(), setting, value)
    res = _upload(user_client, webm)
    assert res.status_code == status, res.text
    assert res.json()["error"]["code"] == code
    assert _files(speech_dir) == []


def test_upload_rejects_bad_input(user_client, speech_dir):
    bad = _upload(user_client, b"kein audio", mime="audio/webm")
    assert bad.status_code == 422 and bad.json()["error"]["code"] == "AUDIO_INVALID"
    text = _upload(user_client, b"hallo", mime="text/plain")
    assert text.status_code == 415
    writing = _upload(user_client, b"x", attempt_id=_attempt(user_client, "ex-open-text"))
    assert writing.status_code == 422
    assert writing.json()["error"]["code"] == "NOT_A_SPEAKING_TASK"
    assert _files(speech_dir) == []


def test_upload_requires_own_attempt(client, seeded, speech_dir):
    from tests.conftest import login_as

    login_as(client, "a@example.de", "A")
    attempt_id = _attempt(client)
    client.cookies.clear()
    login_as(client, "b@example.de", "B")
    res = _upload(client, b"x", attempt_id=attempt_id)
    assert res.status_code == 404


# --- Worker --------------------------------------------------------------------------


def _fake_stt(text=GERMAN, calls=None):
    def transcribe(wav_path, **_kw):
        assert wav_path.suffix == ".wav" and wav_path.exists()
        if calls is not None:
            calls.append(wav_path)
        _, words, segs, dur = stt_gateway.parse_verbose_json(_verbose(text))
        return stt_gateway.Transcript(text, words, dur, "groq", "whisper-large-v3", 42, segs)

    return transcribe


@needs_ffmpeg
def test_worker_transcribes_saves_metrics_and_deletes_audio(
    user_client, speech_dir, webm, db, monkeypatch
):
    calls = []
    monkeypatch.setattr(stt_gateway, "transcribe", _fake_stt(calls=calls))
    sub_id = _upload(user_client, webm).json()["id"]
    assert queue.process_next_job(db) is True

    body = user_client.get(f"/api/submissions/{sub_id}").json()
    assert body["status"] == "done", body
    assert body["transcript"] == GERMAN
    assert body["duration_sec"] == 6.5
    m = body["speech_metrics"]
    assert m["word_count"] == len(GERMAN.split())
    assert m["fluency_band"] in {"niedrig", "mittel", "hoch"}
    assert len(m["words"]) == len(GERMAN.split()) and len(m["words"][0]) == 3
    # Fake-LLM gibt 3; 6,5 s von 60 s Sprechzeit → Regel SHORT_ANSWER begrenzt auf 2
    assert body["feedback"]["score"] == 2
    assert "SHORT_ANSWER" in body["feedback"]["criteria"]["meta"]["applied_rules"]
    assert len(calls) == 1
    # Ses ve geçici wav diskte kalmaz
    assert _files(speech_dir) == []
    db.expire_all()
    sub = db.get(Submission, sub_id)
    assert sub.audio_path is None
    assert sub.speech_metrics.details["stt"]["provider"] == "groq"
    assert sub.speech_metrics.details["words"][0] == ["Ich", 0.0, 0.3]


@needs_ffmpeg
def test_no_speech_fails_without_retry_and_deletes_audio(
    user_client, speech_dir, webm, db, monkeypatch
):
    monkeypatch.setattr(stt_gateway, "transcribe", _fake_stt("Äh ja."))
    sub_id = _upload(user_client, webm).json()["id"]
    queue.process_next_job(db)
    body = user_client.get(f"/api/submissions/{sub_id}").json()
    assert body["status"] == "failed" and body["error_code"] == "NO_SPEECH"
    assert body["can_retry"] is False
    assert _files(speech_dir) == []
    res = user_client.post(f"/api/submissions/{sub_id}/retry")
    assert res.status_code == 409 and res.json()["error"]["code"] == "NOT_RETRYABLE"


@needs_ffmpeg
def test_invalid_audio_in_worker_is_not_retryable(user_client, speech_dir, webm, db):
    sub_id = _upload(user_client, webm).json()["id"]
    (speech_dir / db.get(Submission, sub_id).audio_path).write_bytes(b"kaputt")
    queue.process_next_job(db)
    body = user_client.get(f"/api/submissions/{sub_id}").json()
    assert body["error_code"] == "AUDIO_INVALID" and body["can_retry"] is False
    assert _files(speech_dir) == []


@needs_ffmpeg
def test_stt_outage_keeps_audio_for_retry_until_last_attempt(
    user_client, speech_dir, webm, db, monkeypatch
):
    def down(_wav, **_kw):
        raise stt_gateway.SttUnavailable("groq: HTTP 429")

    monkeypatch.setattr(stt_gateway, "transcribe", down)
    sub_id = _upload(user_client, webm).json()["id"]
    queue.process_next_job(db)
    body = user_client.get(f"/api/submissions/{sub_id}").json()
    assert body["error_code"] == "STT_UNAVAILABLE" and body["can_retry"] is True
    assert len(_files(speech_dir)) == 1  # tekrar denemek için ses duruyor

    # 2. deneme de başarısız, 3. (son) denemede ses silinir
    for expected_files in (1, 0):
        assert user_client.post(f"/api/submissions/{sub_id}/retry").status_code == 200
        queue.process_next_job(db)
        assert len(_files(speech_dir)) == expected_files
    body = user_client.get(f"/api/submissions/{sub_id}").json()
    assert body["attempts_count"] == 3 and body["can_retry"] is False


@needs_ffmpeg
def test_stt_recovers_on_retry(user_client, speech_dir, webm, db, monkeypatch):
    def down(_wav, **_kw):
        raise stt_gateway.SttUnavailable("x")

    monkeypatch.setattr(stt_gateway, "transcribe", down)
    sub_id = _upload(user_client, webm).json()["id"]
    queue.process_next_job(db)
    monkeypatch.setattr(stt_gateway, "transcribe", _fake_stt())
    user_client.post(f"/api/submissions/{sub_id}/retry")
    queue.process_next_job(db)
    body = user_client.get(f"/api/submissions/{sub_id}").json()
    assert body["status"] == "done" and body["transcript"] == GERMAN
    assert _files(speech_dir) == []


@needs_ffmpeg
def test_failed_analysis_keeps_transcript_and_does_not_transcribe_again(
    user_client, speech_dir, webm, db, monkeypatch
):
    calls = []
    monkeypatch.setattr(stt_gateway, "transcribe", _fake_stt(calls=calls))
    original = speaking.analyze_speaking

    def flaky(db_, sub, task):
        raise queue.JobError("LLM_UNAVAILABLE")

    monkeypatch.setattr(speaking, "analyze_speaking", flaky)
    sub_id = _upload(user_client, webm).json()["id"]
    queue.process_next_job(db)
    body = user_client.get(f"/api/submissions/{sub_id}").json()
    assert body["status"] == "failed" and body["error_code"] == "LLM_UNAVAILABLE"
    assert body["transcript"] == GERMAN and body["speech_metrics"] is not None
    assert body["can_retry"] is True
    assert _files(speech_dir) == []

    monkeypatch.setattr(speaking, "analyze_speaking", original)
    user_client.post(f"/api/submissions/{sub_id}/retry")
    queue.process_next_job(db)
    assert user_client.get(f"/api/submissions/{sub_id}").json()["status"] == "done"
    assert len(calls) == 1


@needs_ffmpeg
def test_purge_orphan_audio(user_client, speech_dir, webm, db):
    sub_id = _upload(user_client, webm).json()["id"]
    path = speech_dir / db.get(Submission, sub_id).audio_path
    fresh = speech_dir / "frisch.webm"
    fresh.write_bytes(b"x")
    old = time.time() - 25 * 3600
    os.utime(path, (old, old))
    assert speaking.purge_orphan_audio(db) == 1
    assert _files(speech_dir) == ["frisch.webm"]
    db.expire_all()
    assert db.get(Submission, sub_id).audio_path is None
