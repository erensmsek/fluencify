"""P08 + P04/P05: yazma ve konuşma ödevleri uçtan uca (Eren bulgusu 5).

Akış arayüzdeki gibi: deneme önce `/submit` ile kapatılır, sonra metin/ses gönderilir
(web/src/lib/writing.ts, speaking.ts). Worker sahte LLM/STT ile çalışır; ağa çıkılmaz.

- Teslim edildi, değerlendirme sürüyor → "in_bewertung" (öğretmen ve öğrenci)
- Değerlendirme bitti → "erledigt" + KI puanı (0–5), ayrıntıda geri bildirim
- Anahtar yok (LLM_UNAVAILABLE) → "bewertung_fehler" + kod; sessizce takılı kalmaz
- Süre geçtikten sonra teslim → "verspaetet"
"""

import shutil
import subprocess
import uuid
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import update

from app.ai.llm_gateway import LLMResult, LLMUnavailableError
from app.classes.models import Assignment
from app.core.config import get_settings
from app.submissions import queue, speaking_pipeline, writing_pipeline
from tests.test_hausaufgaben import _assign, _client_student, setup  # noqa: F401 (fixture)
from tests.test_writing_pipeline import _llm_answer

TEXT = (
    "Die Grafik zeigt, wie viele Studierende neben dem Studium arbeiten. Zwischen 2014 und 2026 "
    "ist der Anteil gestiegen, nur im Jahr 2020 ist er wegen der Pandemie gesunken. Im Text wird "
    "erklärt, dass viele Studierende Geld für Miete und Lebensmittel brauchen. Andere möchten "
    "Berufserfahrung sammeln und Kontakte knüpfen. Allerdings brauchen Studierende, die mehr als "
    "fünfzehn Stunden pro Woche arbeiten, oft länger für ihr Studium. Meiner Meinung nach ist ein "
    "Nebenjob sinnvoll, wenn er nicht zu viel Zeit kostet und zum Studienfach passt. Deshalb "
    "sollten Hochschulen flexible Stundenpläne anbieten und Beratung für Studierende mit Job "
    "organisieren, damit niemand sein Studium wegen der Arbeit abbrechen muss."
)
assert 100 <= len(TEXT.split()) <= 150


class FakeLLM:
    def __init__(self, error: Exception | None = None):
        self.error = error
        self.calls = 0

    def __call__(self, messages, schema, task_kind):
        self.calls += 1
        if self.error:
            raise self.error
        return LLMResult(_llm_answer(), "fake", "fake-model", 5, cached=False)


@pytest.fixture
def fake_writing(monkeypatch):
    llm = FakeLLM()
    monkeypatch.setattr(writing_pipeline, "_default_llm", llm)
    monkeypatch.setattr(writing_pipeline.languagetool, "check_text", lambda _t: [])
    return llm


def _write(client, task_id="ex-sch2", item_id="i1", text=TEXT) -> str:
    """Arayüzdeki sıra: deneme → /submit → /api/submissions/writing."""
    att = client.post("/api/attempts", json={"task_id": task_id, "mode": "practice"}).json()
    r = client.post(f"/api/attempts/{att['id']}/submit", json={"responses": {item_id: text}})
    assert r.status_code == 200, r.text
    r = client.post("/api/submissions/writing", json={"attempt_id": att["id"], "text": text})
    assert r.status_code == 202, r.text
    return r.json()["id"]


def _row(teacher, assignment_id, name="Lena"):
    data = teacher.get(f"/api/lehrkraft/hausaufgaben/{assignment_id}/ergebnisse").json()
    return next(r for r in data["rows"] if r["display_name"] == name), data


def test_writing_assignment_end_to_end(db, setup, fake_writing):  # noqa: F811
    teacher, klass, lena = setup
    a = _assign(teacher, klass, task_id="ex-sch2", title="Schreiben: Nebenjob")
    sub_id = _write(lena)

    # Teslim edildi, worker henüz çalışmadı → "In Bewertung" (önceden yanlışlıkla "Erledigt" idi)
    row, data = _row(teacher, a["id"])
    assert row["status"] == "in_bewertung" and row["ki_score"] is None
    assert data["assignment"]["done_count"] == 1
    assert lena.get("/api/hausaufgaben").json()[0]["status"] == "in_bewertung"

    assert queue.process_next_job(db) is True
    assert fake_writing.calls == 1

    row, data = _row(teacher, a["id"])
    assert row["status"] == "erledigt", row
    assert row["ki_score"] is not None and 0 <= row["ki_score"] <= 5
    assert row["percent"] == round(row["ki_score"] / 5 * 100, 1)
    assert lena.get("/api/hausaufgaben").json()[0]["status"] == "erledigt"

    detail = teacher.get(
        f"/api/lehrkraft/hausaufgaben/{a['id']}/ergebnisse/{row['user_id']}"
    ).json()
    sub = detail["submission"]
    assert sub["id"] == sub_id and sub["status"] == "done" and sub["text"] == TEXT
    assert sub["feedback"]["score"] == row["ki_score"]
    assert sub["feedback"]["summary"]
    # Metin KI bloğunda; otomatik puanlanan "Ihr Text: keine Antwort / ✗" satırı gelmez (17.12)
    assert detail["attempts"] == []


def test_writing_without_keys_shows_error_not_stuck(db, setup, monkeypatch):  # noqa: F811
    """Anahtar yoksa gateway LLM_UNAVAILABLE verir: durum net, sessiz takılma yok."""
    monkeypatch.setattr(
        writing_pipeline, "_default_llm", FakeLLM(LLMUnavailableError("kein Anbieter"))
    )
    monkeypatch.setattr(writing_pipeline.languagetool, "check_text", lambda _t: [])
    teacher, klass, lena = setup
    a = _assign(teacher, klass, task_id="ex-sch2")
    _write(lena)
    assert queue.process_next_job(db) is True

    row, _ = _row(teacher, a["id"])
    assert row["status"] == "bewertung_fehler"
    assert row["fehler_code"] == "LLM_UNAVAILABLE" and row["ki_score"] is None
    mine = lena.get("/api/hausaufgaben").json()[0]
    assert mine["status"] == "bewertung_fehler" and mine["fehler_code"] == "LLM_UNAVAILABLE"


def test_late_writing_is_verspaetet_after_evaluation(db, setup, fake_writing):  # noqa: F811
    teacher, klass, lena = setup
    a = _assign(teacher, klass, task_id="ex-sch2")
    db.execute(
        update(Assignment)
        .where(Assignment.id == uuid.UUID(a["id"]))
        .values(
            starts_at=datetime.now(UTC) - timedelta(days=3),
            due_at=datetime.now(UTC) - timedelta(days=1),
        )
    )
    db.commit()
    _write(lena)
    assert _row(teacher, a["id"])[0]["status"] == "in_bewertung"
    queue.process_next_job(db)
    row, _ = _row(teacher, a["id"])
    assert row["status"] == "verspaetet" and row["ki_score"] is not None


# --- Konuşma ------------------------------------------------------------------------------


@pytest.fixture
def speech_dir(tmp_path, monkeypatch):
    d = tmp_path / "speech"
    monkeypatch.setattr(get_settings(), "speech_upload_dir", str(d))
    return d


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg yok")
def test_speaking_assignment_end_to_end(db, setup, speech_dir, tmp_path, monkeypatch):  # noqa: F811
    from app.ai import stt_gateway
    from app.ai.speaking_rubric import SPEAKING_CRITERIA

    words = (
        "Ich finde dass Studierende neben dem Studium arbeiten sollten weil sie dabei "
        "wichtige Erfahrungen sammeln und lernen ihre Zeit gut einzuteilen"
    )

    def transcribe(wav_path, **_kw):
        verbose = {
            "text": words,
            "duration": 45.0,
            "words": [
                {"word": w, "start": i * 0.9, "end": i * 0.9 + 0.6}
                for i, w in enumerate(words.split())
            ],
        }
        text, ws, segs, dur = stt_gateway.parse_verbose_json(verbose)
        return stt_gateway.Transcript(text, ws, dur, "fake", "whisper-fake", 7, segs)

    def llm(_messages, _schema, _kind):
        crit = {k: {"score": 3, "comment": "Verständlich."} for k in SPEAKING_CRITERIA}
        return LLMResult(
            {"score": 3, "summary": "Gut verständlich, Begründung vorhanden.", "criteria": crit},
            "fake",
            "m",
            1,
        )

    monkeypatch.setattr(stt_gateway, "transcribe", transcribe)
    monkeypatch.setattr(speaking_pipeline, "_default_llm", llm)
    monkeypatch.setattr(speaking_pipeline.languagetool, "check_text", lambda _t: [])

    audio = tmp_path / "a.webm"
    subprocess.run(
        ["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi",
         "-i", "sine=frequency=220:duration=3", "-c:a", "libopus", str(audio)],
        check=True,
    )  # fmt: skip

    teacher, klass, lena = setup
    a = _assign(teacher, klass, task_id="ex-spr2", title="Sprechen: Meinung")
    # Arayüzdeki sıra: deneme → /submit (boş) → ses yükleme
    att = lena.post("/api/attempts", json={"task_id": "ex-spr2", "mode": "practice"}).json()
    lena.post(f"/api/attempts/{att['id']}/submit", json={"responses": {}})
    r = lena.post(
        "/api/submissions/speaking",
        data={"attempt_id": att["id"]},
        files={"audio": ("a.webm", audio.read_bytes(), "audio/webm")},
    )
    assert r.status_code == 202, r.text
    assert _row(teacher, a["id"])[0]["status"] == "in_bewertung"

    assert queue.process_next_job(db) is True
    row, _ = _row(teacher, a["id"])
    assert row["status"] == "erledigt", row
    assert row["ki_score"] is not None
    detail = teacher.get(
        f"/api/lehrkraft/hausaufgaben/{a['id']}/ergebnisse/{row['user_id']}"
    ).json()
    sub = detail["submission"]
    assert sub["kind"] == "speaking" and sub["transcript"] == words
    assert sub["feedback"]["score"] == row["ki_score"] and sub["feedback"]["summary"]
    assert sub["speech_metrics"]["word_count"] == len(words.split())
    assert detail["attempts"] == []  # transkript KI bloğunda, "keine Antwort" satırı yok
    assert list(speech_dir.iterdir()) == []  # ses işlendikten sonra silinir


def test_stub_is_not_used_outside_tests():
    """Sahte LLM yalnızca bu testte: üretim kodunda varsayılan gateway çağrılır."""
    assert writing_pipeline._default_llm.__module__ == "app.submissions.writing_pipeline"


def test_new_submission_goes_to_open_assignment_not_finished_one(db, setup, fake_writing):  # noqa: F811
    """Bulgu (tarayıcı testi): tamamlanmış eski ödev, aynı görevin yeni ödevi için yapılan
    teslimi sahiplenmemeli."""
    teacher, klass, lena = setup
    first = _assign(teacher, klass, task_id="ex-sch2", title="Schreiben 1")
    # Eski demo verisindeki gibi: deneme kapatılmamış, gönderim + geri bildirim var
    from app.submissions.models import Feedback, Submission

    att = lena.post("/api/attempts", json={"task_id": "ex-sch2"}).json()
    db.commit()
    sub = Submission(attempt_id=uuid.UUID(att["id"]), kind="writing", text=TEXT, status="done")
    db.add(sub)
    db.flush()
    db.add(Feedback(submission_id=sub.id, score=4, criteria={}))
    db.commit()
    assert _row(teacher, first["id"])[0]["status"] == "erledigt"

    second = _assign(teacher, klass, task_id="ex-sch2", title="Schreiben 2")
    assert _row(teacher, second["id"])[0]["status"] == "offen"
    _write(lena)
    # Önce eski ödevin listesi açılır (bağlama burada olurdu), sonra yenisi
    assert _row(teacher, first["id"])[0]["status"] == "erledigt"
    assert _row(teacher, second["id"])[0]["status"] == "in_bewertung"
    queue.process_next_job(db)
    assert _row(teacher, second["id"])[0]["status"] == "erledigt"
    statuses = {h["title"]: h["status"] for h in lena.get("/api/hausaufgaben").json()}
    assert statuses == {"Schreiben 1": "erledigt", "Schreiben 2": "erledigt"}
