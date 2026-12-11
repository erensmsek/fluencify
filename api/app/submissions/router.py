"""Gönderim API'si (P04-T04, 03 §5).

- `POST /api/submissions/writing` `{attempt_id, text}` → 202 + gönderim kimliği (kuyruğa alınır)
- `POST /api/submissions/speaking` multipart `attempt_id` + `audio` (≤ 10 MB, ≤ 3 dk) → 202 (P05-T03)
- `GET /api/submissions/{id}` → durum + (hazırsa) geri bildirim
- `POST /api/submissions/{id}/retry` → başarısız gönderimi yeniden kuyruğa alır (en fazla 3 deneme)
- `POST /api/submissions/{id}/report` → "Feedback melden": gerekçeyle kaydedilir (P04-T07)
"""

import uuid

from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.attempts.models import Attempt
from app.auth.deps import get_current_user
from app.auth.models import User
from app.content.router import get_task_or_404
from app.core.config import get_settings
from app.core.db import get_db
from app.core.errors import AppError
from app.submissions import speaking
from app.submissions.models import (
    IN_PROGRESS,
    MAX_PROCESSING_ATTEMPTS,
    STATUS_DONE,
    STATUS_FAILED,
    STATUS_QUEUED,
    Feedback,
    FeedbackReport,
    Submission,
)
from app.submissions.queue import requeue_failed
from app.submissions.schemas import (
    AnnotationOut,
    FeedbackOut,
    FeedbackReportCreate,
    FeedbackReportCreated,
    SpeechMetricsOut,
    SubmissionCreated,
    SubmissionOut,
    WritingSubmissionCreate,
)

router = APIRouter(prefix="/api/submissions", tags=["submissions"])


def _can_retry(sub: Submission) -> bool:
    return (
        sub.status == STATUS_FAILED
        and sub.attempts_count < MAX_PROCESSING_ATTEMPTS
        and sub.error_code not in speaking.NOT_RETRYABLE
    )


def _get_own_submission(db: Session, submission_id: uuid.UUID, user: User) -> Submission:
    row = db.execute(
        select(Submission)
        .join(Attempt, Attempt.id == Submission.attempt_id)
        .where(Submission.id == submission_id, Attempt.user_id == user.id)
        .options(
            selectinload(Submission.feedback).selectinload(Feedback.annotations),
            selectinload(Submission.speech_metrics),
        )
    ).scalar_one_or_none()
    # Başkasının gönderimi de "yok" sayılır: varlığı sızdırılmaz.
    if row is None:
        raise AppError(404, "SUBMISSION_NOT_FOUND", "Diese Abgabe wurde nicht gefunden.")
    return row


def _reported(db: Session, sub: Submission, user: User) -> bool:
    return (
        db.scalar(
            select(FeedbackReport.id)
            .where(FeedbackReport.submission_id == sub.id, FeedbackReport.user_id == user.id)
            .limit(1)
        )
        is not None
    )


def _out(sub: Submission, reported: bool = False) -> SubmissionOut:
    fb = sub.feedback if sub.status == STATUS_DONE else None
    sm = sub.speech_metrics
    return SubmissionOut(
        id=sub.id,
        attempt_id=sub.attempt_id,
        kind=sub.kind,
        status=sub.status,
        text=sub.text,
        error_code=sub.error_code,
        attempts_count=sub.attempts_count,
        can_retry=_can_retry(sub),
        created_at=sub.created_at,
        finished_at=sub.finished_at,
        reported=reported,
        transcript=sub.transcript,
        duration_sec=sub.duration_sec,
        speech_metrics=None
        if sm is None
        else SpeechMetricsOut(
            speaking_seconds=sm.speaking_seconds,
            word_count=sm.word_count,
            words_per_minute=sm.words_per_minute,
            pause_count=sm.pause_count,
            long_pause_count=sm.long_pause_count,
            filler_count=sm.filler_count,
            speaking_time_ratio=sm.speaking_time_ratio,
            mean_word_confidence=sm.mean_word_confidence,
            fluency_band=sm.fluency_band,
            fillers=(sm.details or {}).get("fillers", []),
            words=(sm.details or {}).get("words", []),
        ),
        feedback=None
        if fb is None
        else FeedbackOut(
            score=fb.score,
            criteria=fb.criteria or {},
            summary=fb.summary,
            improved_version=fb.improved_version,
            provider=fb.provider,
            model=fb.model,
            from_cache=fb.from_cache,
            annotations=[
                AnnotationOut(
                    start=a.start,
                    end=a.end,
                    category=a.category,
                    source=a.source,
                    original=a.original,
                    suggestion=a.suggestion,
                    explanation=a.explanation,
                )
                for a in fb.annotations
            ],
        ),
    )


def _own_attempt(db: Session, attempt_id: uuid.UUID, user: User) -> Attempt:
    attempt = db.get(Attempt, attempt_id)
    if attempt is None or attempt.user_id != user.id:
        raise AppError(404, "ATTEMPT_NOT_FOUND", "Dieser Versuch wurde nicht gefunden.")
    return attempt


def _ensure_not_busy(db: Session, attempt: Attempt, message: str) -> None:
    busy = db.scalar(
        select(Submission.id).where(
            Submission.attempt_id == attempt.id,
            Submission.status.in_((STATUS_QUEUED, *IN_PROGRESS)),
        )
    )
    if busy is not None:
        raise AppError(409, "SUBMISSION_IN_PROGRESS", message)


# Tarayıcıların MediaRecorder türleri → dosya uzantısı (ffmpeg içeriğe bakar, uzantı bilgi amaçlı)
AUDIO_EXTENSIONS = {
    "audio/webm": "webm",
    "video/webm": "webm",
    "audio/ogg": "ogg",
    "audio/mp4": "m4a",
    "audio/x-m4a": "m4a",
    "audio/aac": "m4a",
    "video/mp4": "m4a",
    "audio/mpeg": "mp3",
    "audio/wav": "wav",
    "audio/x-wav": "wav",
    "audio/wave": "wav",
}


@router.post("/speaking", response_model=SubmissionCreated, status_code=status.HTTP_202_ACCEPTED)
def create_speaking_submission(
    attempt_id: uuid.UUID = Form(...),
    audio: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SubmissionCreated:
    """Konuşma kaydını alır ve kuyruğa koyar. Dosya STT'den sonra silinir (P05-T03)."""
    settings = get_settings()
    attempt = _own_attempt(db, attempt_id, user)
    task = get_task_or_404(db, attempt.task_id)
    if not any(item.type == "speech" for item in task.items):
        raise AppError(
            422, "NOT_A_SPEAKING_TASK", "Zu dieser Aufgabe gibt es keine Sprachaufnahme."
        )
    mime = (audio.content_type or "").split(";")[0].strip().lower()
    ext = AUDIO_EXTENSIONS.get(mime)
    if ext is None:
        raise AppError(415, "AUDIO_TYPE", "Dieses Audioformat wird nicht unterstützt.")
    _ensure_not_busy(db, attempt, "Ihre Aufnahme wird bereits ausgewertet. Bitte warten Sie.")

    name = speaking.new_audio_name(ext)
    path = speaking.audio_path(name)
    size = 0
    try:
        with path.open("wb") as out:
            while chunk := audio.file.read(1024 * 1024):
                size += len(chunk)
                if size > settings.speech_max_bytes:
                    raise AppError(
                        413, "AUDIO_TOO_LARGE", "Die Aufnahme ist zu groß (höchstens 10 MB)."
                    )
                out.write(chunk)
        if size == 0:
            raise AppError(422, "AUDIO_INVALID", "Die Aufnahme ist leer.")
        duration = speaking.probe_duration(path)
        if duration is None:
            raise AppError(422, "AUDIO_INVALID", "Die Aufnahme konnte nicht gelesen werden.")
        # MediaRecorder kapanırken birkaç yüz ms fazla yazabilir: küçük pay
        if duration > settings.speech_max_seconds + 2:
            raise AppError(422, "AUDIO_TOO_LONG", "Die Aufnahme ist zu lang (höchstens 3 Minuten).")
        sub = Submission(
            attempt_id=attempt.id, kind="speaking", audio_path=name, duration_sec=duration
        )
        db.add(sub)
        db.commit()
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    return SubmissionCreated(id=sub.id, status=sub.status)


@router.post("/writing", response_model=SubmissionCreated, status_code=status.HTTP_202_ACCEPTED)
def create_writing_submission(
    body: WritingSubmissionCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SubmissionCreated:
    attempt = _own_attempt(db, body.attempt_id, user)
    task = get_task_or_404(db, attempt.task_id)
    if not any(item.type == "open_text" for item in task.items):
        raise AppError(422, "NOT_A_WRITING_TASK", "Zu dieser Aufgabe gibt es keine Textabgabe.")
    if not body.text.strip():
        raise AppError(422, "TEXT_EMPTY", "Bitte schreiben Sie zuerst einen Text.")

    _ensure_not_busy(db, attempt, "Ihr Text wird bereits geprüft. Bitte warten Sie.")

    sub = Submission(attempt_id=attempt.id, kind="writing", text=body.text)
    db.add(sub)
    db.commit()
    return SubmissionCreated(id=sub.id, status=sub.status)


@router.get("/{submission_id}", response_model=SubmissionOut)
def get_submission(
    submission_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SubmissionOut:
    sub = _get_own_submission(db, submission_id, user)
    return _out(sub, reported=_reported(db, sub, user))


@router.post("/{submission_id}/retry", response_model=SubmissionOut)
def retry_submission(
    submission_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SubmissionOut:
    sub = _get_own_submission(db, submission_id, user)
    if sub.status != STATUS_FAILED:
        raise AppError(
            409, "SUBMISSION_NOT_FAILED", "Diese Abgabe muss nicht erneut gesendet werden."
        )
    if sub.error_code in speaking.NOT_RETRYABLE:
        raise AppError(409, "NOT_RETRYABLE", "Bitte nehmen Sie Ihre Antwort erneut auf.")
    if sub.attempts_count >= MAX_PROCESSING_ATTEMPTS:
        raise AppError(
            409,
            "RETRY_LIMIT_REACHED",
            "Die Abgabe wurde bereits dreimal versucht. Bitte versuchen Sie es später erneut.",
        )
    requeue_failed(db, sub)
    return _out(sub)


@router.post(
    "/{submission_id}/report",
    response_model=FeedbackReportCreated,
    status_code=status.HTTP_201_CREATED,
)
def report_feedback(
    submission_id: uuid.UUID,
    body: FeedbackReportCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FeedbackReportCreated:
    """Öğrenci KI-Einschätzung'u hatalı bulursa gerekçesiyle bildirir (P04-T07)."""
    sub = _get_own_submission(db, submission_id, user)
    if sub.status != STATUS_DONE:
        raise AppError(
            409, "FEEDBACK_NOT_READY", "Zu dieser Abgabe gibt es noch keine Rückmeldung."
        )
    comment = (body.comment or "").strip() or None
    report = FeedbackReport(
        submission_id=sub.id, user_id=user.id, reason=body.reason, comment=comment
    )
    db.add(report)
    db.commit()
    return FeedbackReportCreated(id=report.id)
