"""Kâğıt TestDaF demo verisi (P24-T02, A7).

`seed_demo(db, users)`: "fortgeschritten" (Deniz) 3 gün önce kâğıt Leseverstehen kısa setini
(`papier-lesen-kurz`) bitirmiş olur: LV-2 7/10, LV-3 6/10, iki metin de Antwortbogen'a aktarılmış
→ 13/20, sonuç ekranında `papier_linear_v1` tahmini. Deniz'in sürüm seçimi değişmez (dijital
demo senaryosu bozulmasın); kâğıt modu demoda Lena'nın hesabıyla canlı gösterilir.
Sabit cevaplar: her çalıştırmada aynı veri. Set veya görevler yoksa hiçbir şey yazılmaz.
"""

from __future__ import annotations

from datetime import timedelta

from sqlalchemy.orm import Session

from app.attempts.models import Attempt
from app.attempts.router import grade_attempt
from app.content.models import ExamSetRow, TaskRow
from app.content.schema import ExamSet, Task
from app.exams.models import ExamSession

SET_ID = "papier-lesen-kurz"
# Görev başına doğru cevaplanan ilk n item (geri kalanı yanlış seçenek).
CORRECT = {"lv2-0001": 7, "lv3-0001": 6}


def _responses(task: Task, n_correct: int) -> dict:
    out = {}
    for k, item in enumerate(task.items):
        if k < n_correct:
            out[item.id] = item.answer
        else:
            out[item.id] = next(o.id for o in item.options if o.id != item.answer)
    return out


def seed_demo(db: Session, users) -> dict:
    user = users.fortgeschritten
    row = db.get(ExamSetRow, SET_ID)
    if user is None or row is None or not row.active:
        return {"papier_sessions": 0}
    es = ExamSet.model_validate(row.content)
    tasks = []
    for tid in es.tasks:
        t = db.get(TaskRow, tid)
        if t is None or not t.active:
            return {"papier_sessions": 0}
        tasks.append(Task.model_validate(t.content))

    started = users.now - timedelta(days=3, hours=2)
    booklet_end = started + timedelta(minutes=31)
    finished = booklet_end + timedelta(minutes=6)
    answers = {t.id: _responses(t, CORRECT.get(t.id, 0)) for t in tasks}
    session = ExamSession(
        user_id=user.id,
        exam_set_id=es.id,
        status="finished",
        task_ids=[t.id for t in tasks],
        current_index=len(tasks) - 1,
        speed=1,
        started_at=started,
        finished_at=finished,
        draft={
            "papier": {
                "phase": "transfer",
                "answers": answers,
                "transferred": [t.id for t in tasks],
            }
        },
    )
    db.add(session)
    db.flush()
    raw = max_score = 0
    for t in tasks:
        attempt = Attempt(
            user_id=user.id,
            task_id=t.id,
            mode="exam",
            exam_session_id=session.id,
            max_score=t.max_score(),
            started_at=started,
        )
        db.add(attempt)
        grade_attempt(attempt, t, answers[t.id])
        attempt.submitted_at = finished
        raw += attempt.raw_score or 0
        max_score += attempt.max_score
    session.raw_score = raw
    session.max_score = max_score
    db.flush()
    return {"papier_sessions": 1, "raw_score": raw, "max_score": max_score}
