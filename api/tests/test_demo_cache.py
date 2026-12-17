"""P07-T01: demo güvencesi – STT önbelleği, demo cevapları, önbellek ısıtma."""

from pathlib import Path

import httpx
import pytest
from sqlalchemy import delete, func, select

from app.ai import stt_gateway
from app.ai.cache import AiCacheRow, DbCache
from app.attempts.models import Attempt
from app.auth.models import User
from app.core.config import Settings, get_settings
from app.demo import warm_cache
from app.demo.answers import load_answers
from app.submissions.models import Feedback
from tests.conftest import CONTENT_ROOT, login_as

VERBOSE = {
    "text": "Ich würde das Wohnheim nehmen.",
    "duration": 2.0,
    "words": [
        {"word": w, "start": i * 0.4, "end": i * 0.4 + 0.3}
        for i, w in enumerate(["Ich", "würde", "das", "Wohnheim", "nehmen."])
    ],
    "segments": [],
}


def _settings(**kw) -> Settings:
    return Settings(**{"groq_api_key": "k", "stt_local_url": "", **kw})


class FakeCache:
    def __init__(self):
        self.rows = {}

    def get(self, key):
        return self.rows.get(key)

    def put(self, **kw):
        self.rows[kw["key"]] = type("Row", (), kw)


def _wav(tmp_path: Path, data: bytes = b"RIFF-demo") -> Path:
    p = tmp_path / "a.16k.wav"
    p.write_bytes(data)
    return p


def test_stt_second_call_uses_cache_without_network(tmp_path):
    calls = []

    def handler(request):
        calls.append(request.url.host)
        return httpx.Response(200, json=VERBOSE)

    cache = FakeCache()
    wav = _wav(tmp_path)
    first = stt_gateway.transcribe(
        wav, settings=_settings(), transport=httpx.MockTransport(handler), cache=cache
    )
    offline = httpx.MockTransport(lambda r: pytest.fail("darf nicht ins Netz"))
    second = stt_gateway.transcribe(wav, settings=_settings(), transport=offline, cache=cache)
    assert len(calls) == 1
    assert second.text == first.text
    assert [w.text for w in second.words] == [w.text for w in first.words]
    assert second.provider == "groq" and second.latency_ms == 0
    # Başka ses → önbellekte yok → ağa gider
    with pytest.raises(stt_gateway.SttUnavailable):
        stt_gateway.transcribe(
            _wav(tmp_path, b"anders"),
            settings=_settings(),
            transport=httpx.MockTransport(lambda r: httpx.Response(503)),
            cache=cache,
        )


def test_stt_cache_only_in_demo_mode(db, tmp_path):
    wav = _wav(tmp_path)
    ok = httpx.MockTransport(lambda r: httpx.Response(200, json=VERBOSE))
    stt_gateway.transcribe(wav, settings=_settings(demo_mode=False), transport=ok)
    assert db.scalar(select(func.count()).select_from(AiCacheRow)) == 0  # gerçek kayıtlar yazılmaz
    stt_gateway.transcribe(wav, settings=_settings(demo_mode=True), transport=ok)
    row = DbCache().get(stt_gateway.stt_cache_key(stt_gateway.audio_hash(wav.read_bytes())))
    assert row is not None and row.task_kind == "stt"
    again = stt_gateway.transcribe(
        wav,
        settings=_settings(demo_mode=True),
        transport=httpx.MockTransport(lambda r: pytest.fail("darf nicht ins Netz")),
    )
    assert again.text == VERBOSE["text"]


def test_demo_answers_file():
    answers = load_answers(CONTENT_ROOT)
    assert answers["ex-sch2"].kind == "writing"
    assert answers["ex-sch2"].text and not answers["ex-sch2"].text.endswith("\n")
    spr = answers["ex-spr2"]
    assert spr.kind == "speaking" and spr.audio.is_file()
    assert spr.audio_url == "/media/audio/demo-spr2-antwort.mp3"
    # P24: echte Aufgaben für CONTENT_INCLUDE_EXAMPLES=false
    assert answers["sch2-0002"].kind == "writing" and answers["sch2-0002"].text
    assert answers["spr2-0002"].audio.is_file()


def test_demo_answer_route_only_in_demo_mode(client, seeded, monkeypatch):
    login_as(client)
    assert client.get("/api/demo/answers/ex-sch2").status_code == 404
    assert client.get("/api/health").json()["demo_mode"] is False
    monkeypatch.setattr(get_settings(), "demo_mode", True)
    body = client.get("/api/demo/answers/ex-sch2").json()
    assert body["kind"] == "writing" and body["text"].startswith("Der Text und die Grafik")
    assert client.get("/api/demo/answers/ex-spr2").json()["audio_url"].endswith(".mp3")
    assert client.get("/api/demo/answers/ex-les1").status_code == 404
    assert client.get("/api/health").json()["demo_mode"] is True


def test_demo_answer_route_requires_login(client, monkeypatch):
    monkeypatch.setattr(get_settings(), "demo_mode", True)
    assert client.get("/api/demo/answers/ex-sch2").status_code == 401


def _example_answers():
    """Test içeriği (`seeded`) yalnızca örnek görevleri yükler: o görevlerin hazır cevapları."""
    return {k: v for k, v in load_answers(CONTENT_ROOT).items() if k.startswith("ex-")}


def test_warm_runs_each_answer_and_removes_temp_user(db, seeded, tmp_path, monkeypatch):
    monkeypatch.setattr(get_settings(), "speech_upload_dir", str(tmp_path))
    seen = []

    def fake(db_, sub):
        seen.append((sub.kind, sub.text, sub.audio_path))
        return Feedback(score=3, summary="ok", criteria={}, model="fake")

    answers = _example_answers()
    logs = []
    results = warm_cache.warm(db, answers, {"writing": fake, "speaking": fake}, log=logs.append)
    assert [r["status"] for r in results] == ["done", "done"]
    assert [r["score"] for r in results] == [3, 3]
    assert seen[0] == ("writing", answers["ex-sch2"].text, None)
    assert seen[1][0] == "speaking" and seen[1][2].endswith(".mp3")
    assert db.scalar(select(func.count()).where(User.email == warm_cache.WARM_EMAIL)) == 0
    assert "ex-sch2 (writing): done" in logs[0]


def test_warm_reports_failures(db, seeded, tmp_path, monkeypatch):
    from app.submissions.queue import JobError

    monkeypatch.setattr(get_settings(), "speech_upload_dir", str(tmp_path))

    def broken(db_, sub):
        raise JobError("LLM_UNAVAILABLE")

    results = warm_cache.warm(
        db, _example_answers(), {"writing": broken, "speaking": broken}, log=lambda _: None
    )
    assert {r["error"] for r in results} == {"LLM_UNAVAILABLE"}
    assert db.scalar(select(func.count()).where(User.email == warm_cache.WARM_EMAIL)) == 0


def test_main_refuses_without_demo_mode(monkeypatch):
    monkeypatch.setattr(get_settings(), "demo_mode", False)
    assert warm_cache.main([]) == 2


def test_warm_skips_answers_for_missing_tasks(db, seeded, tmp_path, monkeypatch):
    """P24: örnek görevler yüklü değilken komut düşmez, cevap "skipped" olarak raporlanır."""
    from app.content.models import TaskRow

    monkeypatch.setattr(get_settings(), "speech_upload_dir", str(tmp_path))
    answers = _example_answers()
    db.execute(delete(Attempt).where(Attempt.task_id == "ex-sch2"))
    db.execute(delete(TaskRow).where(TaskRow.id == "ex-sch2"))
    db.commit()
    logs = []
    fake = lambda db_, sub: Feedback(score=3, summary="ok", criteria={}, model="fake")  # noqa: E731
    results = warm_cache.warm(db, answers, {"writing": fake, "speaking": fake}, log=logs.append)
    assert [r["status"] for r in results] == ["skipped", "done"]
    assert "übersprungen" in logs[0]
