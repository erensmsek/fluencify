"""Gönderim kuyruğu: iş alma, takılan işleri kurtarma, işleme (P04-T04, 03 §4).

Worker döngüsü (`app/worker.py`) şunları çağırır:

1. `recover_stale_jobs(db)`: `locked_at` 5 dakikadan eski ve hâlâ işleniyor görünen işler
   (worker çöktüyse) yeniden kuyruğa alınır; deneme hakkı bittiyse `failed (WORKER_TIMEOUT)`.
2. `process_next_job(db)`: `status='queued'` en eski işi `SELECT … FOR UPDATE SKIP LOCKED`
   ile alır. Böylece aynı anda çalışan iki worker hiçbir zaman aynı işi almaz. İş `kind`
   alanına göre işleyiciye (`HANDLERS`) gönderilir.

İşleyici sözleşmesi: `handler(db, submission) -> Feedback`. İşleyici geri bildirimi oluşturur
ama commit etmez (istisna: konuşma işleyicisi transkripti ve `analyzing` geçişini ara adım
olarak commit eder, ses dosyası o anda silinir; `app/submissions/speaking.py`); durum geçişlerini ve commit'i bu modül yapar. İşleyici `JobError(code)`
fırlatırsa gönderim `failed` olur ve `error_code` yazılır. Metin hiçbir durumda değişmez.
"""

from __future__ import annotations

import logging
import time
from collections.abc import Callable
from datetime import UTC, datetime, timedelta

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.submissions.models import (
    IN_PROGRESS,
    MAX_PROCESSING_ATTEMPTS,
    STATUS_ANALYZING,
    STATUS_DONE,
    STATUS_FAILED,
    STATUS_QUEUED,
    STATUS_TRANSCRIBING,
    Feedback,
    Submission,
)

log = logging.getLogger("app.submissions.queue")

STALE_AFTER = timedelta(minutes=5)


class JobError(Exception):
    """İşleyicinin beklenen hata durumu (ör. LLM_UNAVAILABLE, TEXT_TOO_SHORT)."""

    def __init__(self, code: str, message: str = "") -> None:
        super().__init__(message or code)
        self.code = code


Handler = Callable[[Session, Submission], Feedback]


def _writing(db: Session, submission: Submission) -> Feedback:
    # Tembel içe aktarma: writing_pipeline bu modülden JobError alır (döngüsel import olmasın).
    from app.submissions.writing_pipeline import handle_writing

    return handle_writing(db, submission)


def _speaking(db: Session, submission: Submission) -> Feedback:
    from app.submissions.speaking import handle_speaking

    return handle_speaking(db, submission)


HANDLERS: dict[str, Handler] = {"writing": _writing, "speaking": _speaking}


def _now() -> datetime:
    return datetime.now(UTC)


def claim_next_job(db: Session) -> Submission | None:
    """En eski `queued` işi kilitleyip `analyzing`/`transcribing` yapar ve commit eder.

    Başka bir worker'ın o an kilitlediği satır atlanır (SKIP LOCKED).
    """
    sub = db.scalars(
        select(Submission)
        .where(Submission.status == STATUS_QUEUED)
        .order_by(Submission.created_at, Submission.id)
        .limit(1)
        .with_for_update(skip_locked=True)
    ).first()
    if sub is None:
        db.rollback()
        return None
    sub.status = STATUS_TRANSCRIBING if sub.kind == "speaking" else STATUS_ANALYZING
    sub.locked_at = _now()
    sub.attempts_count += 1
    sub.error_code = None
    db.commit()
    return sub


def recover_stale_jobs(db: Session, *, now: datetime | None = None) -> int:
    """Worker çöküşünde yarım kalan işleri kurtarır. Kurtarılan iş sayısını döner."""
    cutoff = (now or _now()) - STALE_AFTER
    stale = (Submission.status.in_(IN_PROGRESS)) & (Submission.locked_at < cutoff)
    requeued = db.execute(
        update(Submission)
        .where(stale, Submission.attempts_count < MAX_PROCESSING_ATTEMPTS)
        .values(status=STATUS_QUEUED, locked_at=None)
    ).rowcount
    failed = db.execute(
        update(Submission)
        .where(stale, Submission.attempts_count >= MAX_PROCESSING_ATTEMPTS)
        .values(
            status=STATUS_FAILED, locked_at=None, error_code="WORKER_TIMEOUT", finished_at=_now()
        )
    ).rowcount
    db.commit()
    if requeued or failed:
        log.warning("Hängende Aufträge: %d neu eingereiht, %d fehlgeschlagen", requeued, failed)
    return requeued + failed


def _fail(db: Session, sub: Submission, code: str) -> None:
    db.rollback()  # işleyicinin yarım bıraktığı değişiklikleri at
    db.refresh(sub)
    sub.status = STATUS_FAILED
    sub.error_code = code
    sub.locked_at = None
    sub.finished_at = _now()
    db.commit()


def run_job(db: Session, sub: Submission, handlers: dict[str, Handler] | None = None) -> None:
    """Alınmış (claimed) bir işi işleyiciye verir ve sonucu kaydeder."""
    handler = (handlers or HANDLERS).get(sub.kind)
    if handler is None:
        _fail(db, sub, "UNKNOWN_KIND")
        return
    started = time.monotonic()

    def ms() -> int:
        return int((time.monotonic() - started) * 1000)

    try:
        feedback = handler(db, sub)
    except JobError as exc:
        log.info(
            "JOB event=failed id=%s kind=%s code=%s ms=%d try=%d",
            sub.id,
            sub.kind,
            exc.code,
            ms(),
            sub.attempts_count,
        )
        _fail(db, sub, exc.code)
        return
    except Exception:  # beklenmeyen hata worker'ı durdurmamalı
        log.exception("JOB event=error id=%s kind=%s ms=%d", sub.id, sub.kind, ms())
        _fail(db, sub, "INTERNAL_ERROR")
        return
    feedback.submission_id = sub.id
    db.add(feedback)
    sub.status = STATUS_DONE
    sub.error_code = None
    sub.locked_at = None
    sub.finished_at = _now()
    db.commit()
    log.info(
        "JOB event=done id=%s kind=%s score=%s ms=%d cache=%s try=%d",
        sub.id,
        sub.kind,
        feedback.score,
        ms(),
        "hit" if feedback.from_cache else "miss",
        sub.attempts_count,
    )


def process_next_job(db: Session, handlers: dict[str, Handler] | None = None) -> bool:
    """Sıradaki işi alır ve işler. İş yoksa False döner."""
    sub = claim_next_job(db)
    if sub is None:
        return False
    run_job(db, sub, handlers)
    return True


def requeue_failed(db: Session, sub: Submission) -> None:
    """Başarısız bir gönderimi yeniden kuyruğa alır (çağıran durumu kontrol eder)."""
    sub.status = STATUS_QUEUED
    sub.error_code = None
    sub.locked_at = None
    sub.finished_at = None
    db.commit()
