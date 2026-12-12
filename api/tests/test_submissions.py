"""Gönderimler ve worker kuyruğu (P04-T04).

Kabul: iki worker aynı işi almıyor; başarısız iş metni kaybetmiyor, retry çalışıyor.
"""

import threading
import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import select

from app.core.db import SessionLocal
from app.submissions import queue
from app.submissions.models import ErrorAnnotation, Feedback, FeedbackReport, Submission
from tests.conftest import login_as

TEXT = "Sehr geehrte Frau Dr. Krüger,\nleider bin ich krank und kann am Freitag nicht kommen."


def _attempt(client, task_id="ex-open-text") -> str:
    res = client.post("/api/attempts", json={"task_id": task_id})
    assert res.status_code == 201, res.text
    return res.json()["id"]


def _submit(client, text=TEXT, attempt_id=None) -> str:
    attempt_id = attempt_id or _attempt(client)
    res = client.post("/api/submissions/writing", json={"attempt_id": attempt_id, "text": text})
    assert res.status_code == 202, res.text
    assert res.json()["status"] == "queued"
    return res.json()["id"]


def _ok_handler(db, sub):
    fb = Feedback(
        score=3,
        criteria={"inhalt": {"score": 3, "comment": "Gut."}},
        summary="Solide.",
        provider="test",
        model="m",
    )
    fb.annotations.append(
        ErrorAnnotation(
            start=0,
            end=5,
            category="grammatik",
            source="languagetool",
            original=sub.text[0:5],
            suggestion="x",
        )
    )
    return fb


def _failing_handler(_db, _sub):
    raise queue.JobError("LLM_UNAVAILABLE")


def _crashing_handler(_db, _sub):
    raise RuntimeError("Absturz")


def _get(client, sub_id):
    res = client.get(f"/api/submissions/{sub_id}")
    assert res.status_code == 200, res.text
    return res.json()


# --- API -----------------------------------------------------------------------------


def test_create_and_get_queued_submission(user_client):
    sub_id = _submit(user_client)
    body = _get(user_client, sub_id)
    assert body["status"] == "queued"
    assert body["text"] == TEXT
    assert body["kind"] == "writing"
    assert body["feedback"] is None
    assert body["can_retry"] is False


def test_requires_login(client, seeded):
    res = client.post(
        "/api/submissions/writing", json={"attempt_id": str(uuid.uuid4()), "text": "Hallo"}
    )
    assert res.status_code == 401


def test_empty_text_is_rejected(user_client):
    res = user_client.post(
        "/api/submissions/writing", json={"attempt_id": _attempt(user_client), "text": "   "}
    )
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "TEXT_EMPTY"


def test_task_without_open_text_is_rejected(user_client):
    res = user_client.post(
        "/api/submissions/writing",
        json={"attempt_id": _attempt(user_client, "ex-single-choice"), "text": TEXT},
    )
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "NOT_A_WRITING_TASK"


def test_second_submission_while_queued_is_409(user_client):
    attempt_id = _attempt(user_client)
    _submit(user_client, attempt_id=attempt_id)
    res = user_client.post(
        "/api/submissions/writing", json={"attempt_id": attempt_id, "text": TEXT}
    )
    assert res.status_code == 409
    assert res.json()["error"]["code"] == "SUBMISSION_IN_PROGRESS"


def test_other_users_cannot_see_or_use(client, seeded):
    login_as(client, email="a@example.de", name="A")
    attempt_id = _attempt(client)
    sub_id = _submit(client, attempt_id=attempt_id)
    client.post("/api/auth/logout")
    login_as(client, email="b@example.de", name="B")

    assert client.get(f"/api/submissions/{sub_id}").status_code == 404
    assert client.post(f"/api/submissions/{sub_id}/retry").status_code == 404
    res = client.post("/api/submissions/writing", json={"attempt_id": attempt_id, "text": TEXT})
    assert res.status_code == 404


# --- Worker: işleme -------------------------------------------------------------------


def test_worker_processes_job_and_feedback_is_returned(user_client, db):
    sub_id = _submit(user_client)
    assert queue.process_next_job(db, {"writing": _ok_handler}) is True
    assert queue.process_next_job(db, {"writing": _ok_handler}) is False

    body = _get(user_client, sub_id)
    assert body["status"] == "done"
    assert body["attempts_count"] == 1
    assert body["finished_at"] is not None
    fb = body["feedback"]
    assert fb["score"] == 3
    assert fb["criteria"]["inhalt"]["score"] == 3
    assert fb["annotations"] == [
        {
            "start": 0,
            "end": 5,
            "category": "grammatik",
            "source": "languagetool",
            "original": "Sehr ",
            "suggestion": "x",
            "explanation": None,
        }
    ]


def test_default_writing_handler_is_the_pipeline(user_client, db, monkeypatch):
    from app.submissions import writing_pipeline

    def fake(db_, sub):
        raise queue.JobError("FAKE_PIPELINE")

    monkeypatch.setattr(writing_pipeline, "handle_writing", fake)
    sub_id = _submit(user_client)
    queue.process_next_job(db)
    body = _get(user_client, sub_id)
    assert (body["status"], body["error_code"]) == ("failed", "FAKE_PIPELINE")


# --- Kabul: başarısız iş metni kaybetmiyor, retry çalışıyor ---------------------------


def test_failed_job_keeps_text_and_retry_works(user_client, db):
    sub_id = _submit(user_client)

    queue.process_next_job(db, {"writing": _failing_handler})
    body = _get(user_client, sub_id)
    assert body["status"] == "failed"
    assert body["error_code"] == "LLM_UNAVAILABLE"
    assert body["text"] == TEXT
    assert body["can_retry"] is True

    res = user_client.post(f"/api/submissions/{sub_id}/retry")
    assert res.status_code == 200, res.text
    assert res.json()["status"] == "queued"
    assert res.json()["error_code"] is None

    queue.process_next_job(db, {"writing": _ok_handler})
    body = _get(user_client, sub_id)
    assert body["status"] == "done"
    assert body["attempts_count"] == 2
    assert body["text"] == TEXT


def test_unexpected_crash_keeps_text(user_client, db):
    sub_id = _submit(user_client)
    queue.process_next_job(db, {"writing": _crashing_handler})
    body = _get(user_client, sub_id)
    assert (body["status"], body["error_code"], body["text"]) == ("failed", "INTERNAL_ERROR", TEXT)
    with SessionLocal() as s:
        assert s.scalar(select(Feedback).where(Feedback.submission_id == uuid.UUID(sub_id))) is None


def test_retry_limit_is_three(user_client, db):
    sub_id = _submit(user_client)
    for _ in range(3):
        queue.process_next_job(db, {"writing": _failing_handler})
        if _get(user_client, sub_id)["can_retry"]:
            assert user_client.post(f"/api/submissions/{sub_id}/retry").status_code == 200

    body = _get(user_client, sub_id)
    assert (body["status"], body["attempts_count"], body["can_retry"]) == ("failed", 3, False)
    res = user_client.post(f"/api/submissions/{sub_id}/retry")
    assert res.status_code == 409
    assert res.json()["error"]["code"] == "RETRY_LIMIT_REACHED"
    assert body["text"] == TEXT


def test_retry_of_non_failed_submission_is_409(user_client):
    sub_id = _submit(user_client)
    res = user_client.post(f"/api/submissions/{sub_id}/retry")
    assert res.status_code == 409
    assert res.json()["error"]["code"] == "SUBMISSION_NOT_FAILED"


# --- Kabul: iki worker aynı işi almıyor ------------------------------------------------


def test_locked_job_is_skipped_by_second_worker(user_client):
    _submit(user_client)
    worker_a, worker_b = SessionLocal(), SessionLocal()
    try:
        # Worker A işi kilitledi ama henüz commit etmedi.
        locked = worker_a.scalars(
            select(Submission).where(Submission.status == "queued").with_for_update()
        ).first()
        assert locked is not None
        # Worker B aynı anda kuyruğa bakıyor: kilitli satırı atlar, beklemez.
        assert queue.claim_next_job(worker_b) is None
        worker_a.rollback()
        # Kilit kalkınca iş alınabilir.
        assert queue.claim_next_job(worker_b) is not None
    finally:
        worker_a.close()
        worker_b.close()


def test_parallel_workers_never_take_the_same_job(client, seeded):
    login_as(client)
    expected = {_submit(client) for _ in range(12)}
    taken: list[str] = []
    lock = threading.Lock()
    start = threading.Barrier(4)

    def worker():
        start.wait()
        with SessionLocal() as s:
            while (sub := queue.claim_next_job(s)) is not None:
                with lock:
                    taken.append(str(sub.id))

    threads = [threading.Thread(target=worker) for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=30)

    assert len(taken) == len(expected)  # hiçbir iş iki kez alınmadı
    assert set(taken) == expected


# --- Takılı kalan işlerin kurtarılması -------------------------------------------------


def _set(sub_id, **values):
    with SessionLocal() as s:
        sub = s.get(Submission, uuid.UUID(sub_id))
        for k, v in values.items():
            setattr(sub, k, v)
        s.commit()


def test_stale_job_is_requeued(user_client, db):
    sub_id = _submit(user_client)
    old = datetime.now(UTC) - timedelta(minutes=6)
    _set(sub_id, status="analyzing", locked_at=old, attempts_count=1)
    fresh_id = _submit(user_client)
    _set(fresh_id, status="analyzing", locked_at=datetime.now(UTC), attempts_count=1)

    assert queue.recover_stale_jobs(db) == 1
    assert _get(user_client, sub_id)["status"] == "queued"
    assert _get(user_client, fresh_id)["status"] == "analyzing"  # 5 dk dolmadı


def test_stale_job_without_attempts_left_fails(user_client, db):
    sub_id = _submit(user_client)
    _set(
        sub_id,
        status="analyzing",
        locked_at=datetime.now(UTC) - timedelta(minutes=10),
        attempts_count=3,
    )
    queue.recover_stale_jobs(db)
    body = _get(user_client, sub_id)
    assert (body["status"], body["error_code"], body["text"]) == ("failed", "WORKER_TIMEOUT", TEXT)


def test_worker_module_registers_all_tables():
    """Worker ayrı bir süreçte yalnızca app.worker'ı yükler; yabancı anahtarlar çözülebilmeli."""
    import subprocess
    import sys

    code = (
        "import app.worker; from app.core.db import Base; from sqlalchemy.orm import configure_mappers;"
        "configure_mappers(); assert 'attempts' in Base.metadata.tables;"
        "Base.metadata.tables['submissions'].c.attempt_id.references(Base.metadata.tables['attempts'].c.id)"
    )
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


# --- Feedback melden (P04-T07) -------------------------------------------------------


def _done_submission(client, db) -> str:
    sub_id = _submit(client)
    assert queue.process_next_job(db, {"writing": _ok_handler}) is True
    return sub_id


def test_report_is_saved_with_reason(user_client, db):
    sub_id = _done_submission(user_client, db)
    assert _get(user_client, sub_id)["reported"] is False

    res = user_client.post(
        f"/api/submissions/{sub_id}/report",
        json={"reason": "bewertung", "comment": "  Die Punktzahl ist zu niedrig.  "},
    )
    assert res.status_code == 201, res.text

    db.expire_all()
    rows = db.scalars(select(FeedbackReport)).all()
    assert len(rows) == 1
    row = rows[0]
    assert (str(row.submission_id), row.reason, row.comment) == (
        sub_id,
        "bewertung",
        "Die Punktzahl ist zu niedrig.",
    )
    assert str(row.id) == res.json()["id"]
    assert _get(user_client, sub_id)["reported"] is True


def test_report_without_comment(user_client, db):
    sub_id = _done_submission(user_client, db)
    res = user_client.post(
        f"/api/submissions/{sub_id}/report", json={"reason": "fehlermarkierung", "comment": "  "}
    )
    assert res.status_code == 201
    db.expire_all()
    assert db.scalars(select(FeedbackReport.comment)).one() is None


def test_report_requires_finished_feedback(user_client):
    sub_id = _submit(user_client)
    res = user_client.post(f"/api/submissions/{sub_id}/report", json={"reason": "sonstiges"})
    assert res.status_code == 409
    assert res.json()["error"]["code"] == "FEEDBACK_NOT_READY"


def test_report_validates_reason_and_comment_length(user_client, db):
    sub_id = _done_submission(user_client, db)
    url = f"/api/submissions/{sub_id}/report"
    assert user_client.post(url, json={"reason": "egal"}).status_code == 422
    too_long = {"reason": "sonstiges", "comment": "x" * 1001}
    assert user_client.post(url, json=too_long).status_code == 422


def test_other_users_cannot_report(client, seeded, db):
    login_as(client, email="a@example.de", name="A")
    sub_id = _done_submission(client, db)
    client.post("/api/auth/logout")
    login_as(client, email="b@example.de", name="B")
    res = client.post(f"/api/submissions/{sub_id}/report", json={"reason": "bewertung"})
    assert res.status_code == 404


def test_job_log_line_is_key_value(user_client, db, caplog):
    """P04-T09: worker her iş için tek satırlık yapılandırılmış log yazar (metin yok)."""
    _submit(user_client)
    with caplog.at_level("INFO", logger="app.submissions.queue"):
        queue.process_next_job(db, {"writing": _failing_handler})
    line = next(r.getMessage() for r in caplog.records if "JOB event=" in r.getMessage())
    assert "event=failed" in line and "kind=writing" in line and "code=LLM_UNAVAILABLE" in line
    assert "ms=" in line and TEXT not in line
