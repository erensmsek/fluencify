"""Sınav oturumu API'si (P06-T01).

Kurallar sunucuda uygulanır:
- Görevler sabit sırayla çözülür; geçerli görev dışındaki bir göreve cevap → 409 TASK_CLOSED.
- Her görevin bir bitiş zamanı vardır (`current_deadline`). Süre + 5 sn tolerans geçince görev,
  o ana kadar ara kaydedilen cevaplarla (`draft`) kapanır, puanlanır ve sıradakine geçilir.
  Bu denetim her istekte yapılır (ayrı bir zamanlayıcı yok); kullanıcı uzun süre uzak kaldıysa
  birden fazla görev art arda kapanabilir. Sıradaki görevin süresi öncekinin bitişinden başlar.
- Oturum yarıda kalırsa aynı görevden ve kalan süreyle devam edilir.
"""

import uuid
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.attempts.models import Attempt
from app.attempts.router import grade_attempt
from app.auth.deps import get_current_user
from app.auth.models import User
from app.content.models import ExamSetRow
from app.content.public import public_task
from app.content.router import get_task_or_404
from app.content.schema import ExamSet
from app.content.task_type_rules import task_type_name
from app.core.config import get_settings
from app.core.db import get_db
from app.core.errors import AppError
from app.exams import papier
from app.exams.models import ExamSession
from app.exams.schemas import (
    ExamResultOut,
    ExamSessionCreate,
    ExamSessionOut,
    ExamSetList,
    ExamSetOut,
    ExamSetTaskOut,
    ExamTaskResult,
    ExamTypeStat,
    PapierAnswer,
    PapierStateOut,
    PapierTransfer,
    ScoreEstimateOut,
    TaskAnswer,
)
from app.exams.score_estimate import estimate
from app.exams.timing import task_seconds

router = APIRouter(tags=["exams"])

GRACE_SECONDS = 5


def _now() -> datetime:
    return datetime.now(UTC)


def _get_set(db: Session, set_id: str) -> ExamSet:
    row = db.get(ExamSetRow, set_id)
    if row is None or not row.active:
        raise AppError(404, "EXAM_SET_NOT_FOUND", "Diese Prüfung gibt es nicht.")
    return ExamSet.model_validate(row.content)


def _own_session(db: Session, session_id: uuid.UUID, user: User, lock: bool = False) -> ExamSession:
    stmt = select(ExamSession).where(ExamSession.id == session_id)
    if lock:
        stmt = stmt.with_for_update()
    s = db.scalars(stmt).first()
    if s is None or s.user_id != user.id:
        raise AppError(404, "EXAM_SESSION_NOT_FOUND", "Diese Prüfungssitzung gibt es nicht.")
    return s


def _seconds(db: Session, s: ExamSession, index: int) -> int:
    return max(1, round(task_seconds(get_task_or_404(db, s.task_ids[index])) / s.speed))


def _open_task(db: Session, s: ExamSession, index: int, starts_at: datetime) -> None:
    """`index`. görevi başlatır: deneme açılır, bitiş zamanı yazılır."""
    task = get_task_or_404(db, s.task_ids[index])
    attempt = Attempt(
        user_id=s.user_id,
        task_id=task.id,
        mode="exam",
        exam_session_id=s.id,
        max_score=task.max_score(),
    )
    db.add(attempt)
    db.flush()
    s.current_index = index
    s.current_attempt_id = attempt.id
    s.current_deadline = starts_at + timedelta(seconds=_seconds(db, s, index))
    s.draft = None


def _close_current(db: Session, s: ExamSession, responses: dict | None, at: datetime) -> None:
    """Geçerli görevi puanlar ve sıradakini açar (yoksa oturum biter)."""
    attempt = db.get(Attempt, s.current_attempt_id)
    if attempt is not None and attempt.status != "submitted":
        task = get_task_or_404(db, attempt.task_id)
        grade_attempt(attempt, task, responses if responses is not None else (s.draft or {}))
    nxt = s.current_index + 1
    if nxt < len(s.task_ids):
        _open_task(db, s, nxt, at)
        return
    attempts = db.scalars(select(Attempt).where(Attempt.exam_session_id == s.id)).all()
    s.status = "finished"
    s.finished_at = at
    s.raw_score = sum(a.raw_score or 0 for a in attempts)
    s.max_score = sum(a.max_score or 0 for a in attempts)
    s.current_attempt_id = None
    s.current_deadline = None
    s.draft = None


def _enforce_deadline(db: Session, s: ExamSession, now: datetime) -> None:
    """Süresi (tolerans dahil) geçen görevleri kapatır; zincirleme olabilir."""
    if papier.is_papier(s):  # P16-T04: kâğıt modunda aşama (kitapçık/aktarma) süreleri
        papier.enforce(db, s, _get_set(db, s.exam_set_id), now)
        return
    while (
        s.status == "active"
        and s.current_deadline is not None
        and now > s.current_deadline + timedelta(seconds=GRACE_SECONDS)
    ):
        _close_current(db, s, None, s.current_deadline)


def _papier_out(db: Session, s: ExamSession, es: ExamSet, now: datetime) -> ExamSessionOut:
    """Kâğıt modu (P16-T04): `task` öğrencinin baktığı görev, `papier` tüm bölüm."""
    active = s.status == "active"
    state = s.draft["papier"]  # type: ignore[index]
    tasks = [get_task_or_404(db, tid) for tid in s.task_ids]
    phase_seconds = (
        es.rules.transfer_seconds or 0
        if state["phase"] == papier.TRANSFER
        else papier.booklet_seconds(es)
    )
    phase_seconds = max(1, round(phase_seconds / s.speed))
    current = s.task_ids[s.current_index]
    return ExamSessionOut(
        id=s.id,
        exam_set_id=s.exam_set_id,
        title=es.title,
        section=es.section.value if es.section else None,
        status=s.status,
        index=s.current_index,
        total=len(s.task_ids),
        task=public_task(tasks[s.current_index]) if active else None,
        attempt_id=None,
        deadline=s.current_deadline if active else None,
        remaining_seconds=(
            max(0.0, (s.current_deadline - now).total_seconds())
            if active and s.current_deadline
            else None
        ),
        task_seconds=phase_seconds if active else None,
        server_time=now,
        draft=state["answers"].get(current) if active else None,
        speed=s.speed,
        papier=PapierStateOut(
            phase=state["phase"],
            phase_seconds=phase_seconds,
            tasks=[public_task(t) for t in tasks] if active else [],
            answers=state["answers"] if active else {},
            transferred=state["transferred"],
        ),
    )


def _out(db: Session, s: ExamSession, es: ExamSet, now: datetime) -> ExamSessionOut:
    if papier.is_papier(s):
        return _papier_out(db, s, es, now)
    active = s.status == "active"
    task = get_task_or_404(db, s.task_ids[s.current_index]) if active else None
    remaining = (
        max(0.0, (s.current_deadline - now).total_seconds())
        if active and s.current_deadline
        else None
    )
    attempt = db.get(Attempt, s.current_attempt_id) if active and s.current_attempt_id else None
    return ExamSessionOut(
        id=s.id,
        exam_set_id=s.exam_set_id,
        title=es.title,
        section=es.section.value if es.section else None,
        status=s.status,
        index=s.current_index,
        total=len(s.task_ids),
        task=public_task(task) if task else None,
        attempt_id=s.current_attempt_id if active else None,
        deadline=s.current_deadline if active else None,
        remaining_seconds=remaining,
        task_seconds=_seconds(db, s, s.current_index) if active else None,
        server_time=now,
        draft=s.draft if active else None,
        audio_played_at=(attempt.audio_played_at or {}) if attempt else {},
        speed=s.speed,
    )


# ------------------------------------------------------------------------------ sınav setleri


@router.get("/api/exam-sets", response_model=ExamSetList)
def list_exam_sets(
    _: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> ExamSetList:
    rows = db.scalars(
        select(ExamSetRow).where(ExamSetRow.active.is_(True)).order_by(ExamSetRow.id)
    ).all()
    return ExamSetList(items=[_set_out(db, ExamSet.model_validate(r.content)) for r in rows])


@router.get("/api/exam-sets/{set_id}", response_model=ExamSetOut)
def get_exam_set(
    set_id: str, _: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> ExamSetOut:
    return _set_out(db, _get_set(db, set_id))


def _set_out(db: Session, es: ExamSet) -> ExamSetOut:
    tasks = []
    for tid in es.tasks:
        task = get_task_or_404(db, tid)
        tasks.append(
            ExamSetTaskOut(
                task_id=tid, task_type=task.task_type, title=task.title, seconds=task_seconds(task)
            )
        )
    return ExamSetOut(
        id=es.id,
        kind=es.kind,
        section=es.section.value if es.section else None,
        exam_format=es.exam_format.value,
        title=es.title,
        # Kâğıt modunda süre bölüm başınadır (P16-T04), görev süreleri toplanmaz.
        total_seconds=es.rules.section_seconds
        if papier.is_papier_set(es)
        else sum(t.seconds for t in tasks),
        tasks=tasks,
    )


# ------------------------------------------------------------------------------ oturum


@router.post(
    "/api/exam-sessions", response_model=ExamSessionOut, status_code=status.HTTP_201_CREATED
)
def start_session(
    body: ExamSessionCreate,
    response: Response,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ExamSessionOut:
    es = _get_set(db, body.exam_set_id)
    if body.speed > 1 and not get_settings().demo_mode:
        raise AppError(
            403, "SPEED_NOT_ALLOWED", "Die Zeitbeschleunigung gibt es nur im Demo-Modus."
        )
    now = _now()
    existing = db.scalars(
        select(ExamSession)
        .where(
            ExamSession.user_id == user.id,
            ExamSession.exam_set_id == es.id,
            ExamSession.status == "active",
        )
        .order_by(ExamSession.started_at.desc())
        .with_for_update()
        .limit(1)
    ).first()
    if existing is not None:
        # Yarıda kalan oturum sürdürülür (yeni oturum açılmaz).
        _enforce_deadline(db, existing, now)
        db.commit()
        if existing.status == "active":
            response.status_code = status.HTTP_200_OK
            return _out(db, existing, es, now)
    s = ExamSession(
        user_id=user.id,
        exam_set_id=es.id,
        task_ids=list(es.tasks),
        speed=body.speed,
        status="active",
    )
    db.add(s)
    db.flush()
    if papier.is_papier_set(es):
        papier.start(s, es, now)
    else:
        _open_task(db, s, 0, now)
    db.commit()
    return _out(db, s, es, now)


@router.get("/api/exam-sessions/{session_id}/current", response_model=ExamSessionOut)
def current(
    session_id: uuid.UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> ExamSessionOut:
    s = _own_session(db, session_id, user, lock=True)
    now = _now()
    _enforce_deadline(db, s, now)
    db.commit()
    return _out(db, s, _get_set(db, s.exam_set_id), now)


def _check_current(db: Session, s: ExamSession, task_index: int, now: datetime) -> None:
    if papier.is_papier(s):
        raise AppError(409, "PAPIER_MODE", "Diese Prüfung läuft im papierbasierten Modus.")
    _enforce_deadline(db, s, now)
    if s.status != "active" or task_index != s.current_index:
        db.commit()  # süre aşımı kapanışları kalıcı olsun
        raise AppError(
            409,
            "TASK_CLOSED",
            "Diese Aufgabe ist abgeschlossen. Sie können nicht zurückkehren.",
        )


@router.post("/api/exam-sessions/{session_id}/answer", response_model=ExamSessionOut)
def save_answer(
    session_id: uuid.UUID,
    body: TaskAnswer,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ExamSessionOut:
    """Geçerli görevin cevaplarını ara kaydeder (süre dolunca bunlar puanlanır)."""
    s = _own_session(db, session_id, user, lock=True)
    now = _now()
    _check_current(db, s, body.task_index, now)
    s.draft = dict(body.responses)
    db.commit()
    return _out(db, s, _get_set(db, s.exam_set_id), now)


@router.post("/api/exam-sessions/{session_id}/next", response_model=ExamSessionOut)
def next_task(
    session_id: uuid.UUID,
    body: TaskAnswer,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ExamSessionOut:
    """Geçerli görevi verilen cevaplarla kapatır, puanlar ve sıradakine geçer."""
    s = _own_session(db, session_id, user, lock=True)
    now = _now()
    _check_current(db, s, body.task_index, now)
    _close_current(db, s, body.responses, now)
    db.commit()
    return _out(db, s, _get_set(db, s.exam_set_id), now)


# ------------------------------------------------------------------------------ kâğıt modu (P16-T04)


def _papier_session(db: Session, session_id: uuid.UUID, user: User) -> tuple[ExamSession, ExamSet]:
    s = _own_session(db, session_id, user, lock=True)
    if not papier.is_papier(s):
        raise AppError(
            409, "NOT_PAPIER_MODE", "Diese Prüfung läuft nicht im papierbasierten Modus."
        )
    es = _get_set(db, s.exam_set_id)
    return s, es


def _papier_step(db: Session, s: ExamSession, es: ExamSet, now: datetime, action) -> ExamSessionOut:
    papier.enforce(db, s, es, now)
    try:
        action()
    finally:
        db.commit()  # süre aşımı kapanışları hata olsa da kalıcı olsun
    return _out(db, s, es, now)


@router.post("/api/exam-sessions/{session_id}/papier/answer", response_model=ExamSessionOut)
def papier_answer(
    session_id: uuid.UUID,
    body: PapierAnswer,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ExamSessionOut:
    """Kitapçığa ara kayıt; bölüm içinde her göreve gidilebilir (allow_back)."""
    s, es = _papier_session(db, session_id, user)
    return _papier_step(
        db, s, es, _now(), lambda: papier.save_answers(s, body.task_index, body.responses)
    )


@router.post("/api/exam-sessions/{session_id}/papier/antwortbogen", response_model=ExamSessionOut)
def papier_to_transfer(
    session_id: uuid.UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> ExamSessionOut:
    """Kitapçığı erken bitirir, aktarma süresini başlatır."""
    s, es = _papier_session(db, session_id, user)
    now = _now()
    return _papier_step(db, s, es, now, lambda: papier.to_transfer(db, s, es, now))


@router.post("/api/exam-sessions/{session_id}/papier/transfer", response_model=ExamSessionOut)
def papier_transfer(
    session_id: uuid.UUID,
    body: PapierTransfer,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ExamSessionOut:
    """Bir görevin cevaplarını Antwortbogen'a aktarır."""
    s, es = _papier_session(db, session_id, user)
    return _papier_step(db, s, es, _now(), lambda: papier.transfer_task(s, body.task_index))


@router.post("/api/exam-sessions/{session_id}/papier/abgeben", response_model=ExamSessionOut)
def papier_hand_in(
    session_id: uuid.UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> ExamSessionOut:
    """Antwortbogen'u teslim eder; yalnızca aktarılan görevler puanlanır."""
    s, es = _papier_session(db, session_id, user)
    now = _now()
    return _papier_step(db, s, es, now, lambda: papier.hand_in(db, s, now))


@router.get("/api/exam-sessions/{session_id}/result", response_model=ExamResultOut)
def result(
    session_id: uuid.UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> ExamResultOut:
    s = _own_session(db, session_id, user, lock=True)
    _enforce_deadline(db, s, _now())
    db.commit()
    if s.status != "finished":
        raise AppError(409, "EXAM_NOT_FINISHED", "Die Prüfung ist noch nicht beendet.")
    es = _get_set(db, s.exam_set_id)
    attempts = {
        a.task_id: a
        for a in db.scalars(select(Attempt).where(Attempt.exam_session_id == s.id)).all()
    }
    tasks = []
    for i, tid in enumerate(s.task_ids):
        task = get_task_or_404(db, tid)
        a = attempts.get(tid)
        tasks.append(
            ExamTaskResult(
                index=i,
                task_id=tid,
                task_type=task.task_type,
                skill=task.skill.value,
                title=task.title,
                attempt_id=a.id if a else None,
                raw_score=(a.raw_score or 0) if a else 0,
                max_score=task.max_score(),
            )
        )
    raw, max_score = s.raw_score or 0, s.max_score
    est = estimate(es.score_estimate, raw, max_score)
    return ExamResultOut(
        id=s.id,
        exam_set_id=s.exam_set_id,
        title=es.title,
        section=es.section.value if es.section else None,
        started_at=s.started_at,
        finished_at=s.finished_at,
        raw_score=raw,
        max_score=max_score,
        estimate=ScoreEstimateOut(method=est.method, scaled=est.scaled, tdn=est.tdn),
        by_type=type_stats(tasks),
        tasks=tasks,
    )


def type_stats(tasks: list[ExamTaskResult], weakest: int = 2) -> list[ExamTypeStat]:
    """Görev tipi bazında doğru oranı; en düşük oranlı `weakest` tip (tam puan hariç) işaretlenir."""
    order: list[str] = []
    acc: dict[str, list] = {}
    for t in tasks:
        if t.task_type not in acc:
            order.append(t.task_type)
            acc[t.task_type] = [t.skill, 0, 0]
        acc[t.task_type][1] += t.raw_score
        acc[t.task_type][2] += t.max_score
    stats = [
        ExamTypeStat(
            task_type=tt,
            task_type_name=task_type_name(tt),
            skill=acc[tt][0],
            raw_score=acc[tt][1],
            max_score=acc[tt][2],
            ratio=round(acc[tt][1] / acc[tt][2], 3) if acc[tt][2] else 0.0,
            weak=False,
        )
        for tt in order
    ]
    # Eşit oranda daha çok puan kaybedilen tip öne geçer
    candidates = sorted(
        (x for x in stats if x.ratio < 1),
        key=lambda x: (x.ratio, -(x.max_score - x.raw_score)),
    )[:weakest]
    weak = {x.task_type for x in candidates}
    return [x.model_copy(update={"weak": x.task_type in weak}) for x in stats]
