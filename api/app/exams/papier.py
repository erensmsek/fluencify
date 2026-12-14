"""Kâğıt tabanlı sınav modu (P16-T04): `ExamSet.rules.timing_scope == "section"`.

Gerçek kâğıt sınavdaki gibi:
1. **Kitapçık (booklet):** bölümün tek bir süresi vardır. Öğrenci bölümdeki metinler/görevler
   arasında serbestçe gezinir (`allow_back`), cevaplarını "kitapçığa" yazar (ara kayıt).
2. **Aktarma (transfer):** kitapçık süresi bitince (veya öğrenci erken geçince) `transfer_seconds`
   başlar. "Antwortbogen" ekranında her görevin cevapları özet olarak görünür; öğrenci görev
   görev "übertragen" der. Süre bitince oturum kapanır. **Aktarılmayan görev puanlanmaz** (0).

Durum `ExamSession.draft["papier"]` içinde tutulur (yeni tablo/migrasyon yok):
    {"phase": "booklet" | "transfer", "answers": {task_id: responses},
     "transferred": [task_id, ...]}
`current_deadline` o anki aşamanın bitişidir; `current_index` öğrencinin baktığı görevdir.
Denemeler (Attempt) oturum bitince açılıp puanlanır; sonuç ekranı (P06-T04) değişmeden çalışır.
"""

from __future__ import annotations

from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.attempts.models import Attempt
from app.attempts.router import grade_attempt
from app.content.router import get_task_or_404
from app.content.schema import ExamSet
from app.core.errors import AppError
from app.exams.models import ExamSession

GRACE_SECONDS = 5
BOOKLET, TRANSFER = "booklet", "transfer"


def is_papier_set(es: ExamSet) -> bool:
    return es.rules.timing_scope == "section"


def is_papier(s: ExamSession) -> bool:
    return isinstance(s.draft, dict) and "papier" in s.draft


def booklet_seconds(es: ExamSet) -> int:
    """Kitapçık süresi = bölüm süresi − aktarma süresi (section_seconds aktarmayı içerir)."""
    total = es.rules.section_seconds or 0
    return max(1, total - (es.rules.transfer_seconds or 0))


def _state(s: ExamSession) -> dict:
    return s.draft["papier"]  # type: ignore[index]


def _set_state(s: ExamSession, state: dict) -> None:
    # JSONB değişikliğinin algılanması için yeni sözlük atanır.
    s.draft = {"papier": state}


def _scaled(seconds: int, s: ExamSession) -> int:
    return max(1, round(seconds / s.speed))


def start(s: ExamSession, es: ExamSet, now: datetime) -> None:
    s.current_index = 0
    s.current_attempt_id = None
    s.current_deadline = now + timedelta(seconds=_scaled(booklet_seconds(es), s))
    _set_state(s, {"phase": BOOKLET, "answers": {}, "transferred": []})


def _begin_transfer(db: Session, s: ExamSession, es: ExamSet, at: datetime) -> None:
    state = dict(_state(s))
    state["phase"] = TRANSFER
    if es.rules.transfer_seconds:
        _set_state(s, state)
        s.current_deadline = at + timedelta(seconds=_scaled(es.rules.transfer_seconds, s))
        return
    # Aktarma süresi yoksa (ör. SA, MA) kitapçık cevapları doğrudan değerlendirilir.
    state["transferred"] = list(s.task_ids)
    _set_state(s, state)
    finish(db, s, at)


def finish(db: Session, s: ExamSession, at: datetime) -> None:
    """Her görev için deneme açar; yalnızca aktarılan görevlerin cevapları puanlanır."""
    state = _state(s)
    transferred = set(state.get("transferred", []))
    raw = max_score = 0
    for tid in s.task_ids:
        task = get_task_or_404(db, tid)
        attempt = Attempt(
            user_id=s.user_id,
            task_id=tid,
            mode="exam",
            exam_session_id=s.id,
            max_score=task.max_score(),
        )
        db.add(attempt)
        responses = state["answers"].get(tid, {}) if tid in transferred else {}
        grade_attempt(attempt, task, responses)
        raw += attempt.raw_score or 0
        max_score += attempt.max_score or 0
    db.flush()
    s.status = "finished"
    s.finished_at = at
    s.raw_score = raw
    s.max_score = max_score
    s.current_attempt_id = None
    s.current_deadline = None
    # Kitapçık ve aktarma bilgisi sonradan bakmak için draft'ta kalır.


def enforce(db: Session, s: ExamSession, es: ExamSet, now: datetime) -> None:
    """Süresi (tolerans dahil) geçen aşamayı kapatır: kitapçık → aktarma → bitiş."""
    while (
        s.status == "active"
        and s.current_deadline is not None
        and now > s.current_deadline + timedelta(seconds=GRACE_SECONDS)
    ):
        at = s.current_deadline
        if _state(s)["phase"] == BOOKLET:
            _begin_transfer(db, s, es, at)
        else:
            finish(db, s, at)


def _require_phase(s: ExamSession, phase: str) -> None:
    if s.status != "active" or _state(s)["phase"] != phase:
        raise AppError(
            409,
            "PAPIER_PHASE_CLOSED",
            "Dieser Prüfungsteil ist beendet."
            if phase == BOOKLET
            else "Die Zeit zum Übertragen ist abgelaufen.",
        )


def save_answers(s: ExamSession, task_index: int, responses: dict) -> None:
    """Kitapçığa yazar; bölüm içinde her göreve (geri dahil) cevap verilebilir."""
    _require_phase(s, BOOKLET)
    if not 0 <= task_index < len(s.task_ids):
        raise AppError(422, "TASK_INDEX_INVALID", "Diese Aufgabe gibt es in dieser Prüfung nicht.")
    state = dict(_state(s))
    state["answers"] = {**state["answers"], s.task_ids[task_index]: dict(responses)}
    _set_state(s, state)
    s.current_index = task_index


def to_transfer(db: Session, s: ExamSession, es: ExamSet, now: datetime) -> None:
    """Öğrenci kitapçığı erken bitirir ve Antwortbogen'a geçer."""
    _require_phase(s, BOOKLET)
    _begin_transfer(db, s, es, now)


def transfer_task(s: ExamSession, task_index: int) -> None:
    """Bir görevin kitapçık cevaplarını Antwortbogen'a aktarır (yalnızca aktarma aşamasında)."""
    _require_phase(s, TRANSFER)
    if not 0 <= task_index < len(s.task_ids):
        raise AppError(422, "TASK_INDEX_INVALID", "Diese Aufgabe gibt es in dieser Prüfung nicht.")
    state = dict(_state(s))
    tid = s.task_ids[task_index]
    if tid not in state["transferred"]:
        state["transferred"] = [*state["transferred"], tid]
    _set_state(s, state)


def hand_in(db: Session, s: ExamSession, now: datetime) -> None:
    """Antwortbogen'u teslim eder (aktarma süresi bitmeden)."""
    _require_phase(s, TRANSFER)
    finish(db, s, now)
