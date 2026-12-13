"""Demo ilerleme verisi (P06-T06): kayıtlı bir hesaba son 30 güne yayılmış örnek sonuçlar ekler.

Kullanım (yalnızca DEMO_MODE=true iken):
    python -m app.progress.demo_data demo@example.de

Hesap oluşturmaz ve şifreye dokunmaz; hesap önce arayüzden kaydedilir. Veriler sabit tohumla
üretilir (her çalıştırmada aynı), puanlar zamanla hafifçe yükselir. Örnek görevler
(content/_examples, CONTENT_INCLUDE_EXAMPLES=true) yüklü olmalıdır.
"""

from __future__ import annotations

import random
import sys
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.attempts.models import Attempt
from app.auth.models import User
from app.content.models import ExamSetRow, TaskRow
from app.content.schema import Task
from app.core.config import get_settings
from app.core.db import SessionLocal
from app.exams.models import ExamSession
from app.submissions.models import ErrorAnnotation, Feedback, Submission

# (görev, temel başarı oranı): bazı tipler bilerek zayıf
AUTO_TASKS = [
    ("ex-les1", 0.75),
    ("ex-les2", 0.6),
    ("ex-les3", 0.4),
    ("ex-les5", 0.55),
    ("ex-hoe1", 0.65),
    ("ex-hoe4", 0.35),
]
KI_TASKS = [("ex-sch2", "writing"), ("ex-spr2", "speaking"), ("ex-spr3", "speaking")]
WRITING_ERRORS = [
    "grammatik",
    "grammatik",
    "grammatik",
    "rechtschreibung",
    "wortschatz",
    "kohaerenz",
]
SPEAKING_ERRORS = ["grammatik", "wortschatz", "wortschatz", "kohaerenz", "aufgabe"]
SIM_SET = "ex-lesen-sim"


def add_demo_data(db: Session, user: User, now: datetime | None = None, seed: int = 7) -> int:
    """Demo verisini ekler; eklenen değerlendirilmiş sonuç sayısını döndürür."""
    rng = random.Random(seed)
    now = now or datetime.now(UTC)
    tasks = {r.id: r for r in db.scalars(select(TaskRow).where(TaskRow.active.is_(True)))}
    count = 0
    for day in range(29, -1, -1):
        if rng.random() < 0.35:  # her gün çalışılmaz
            continue
        progress = (29 - day) / 29 * 0.2  # 30 günde +%20
        for _ in range(rng.randint(1, 2)):
            tid, base = rng.choice(AUTO_TASKS)
            if tid not in tasks:
                continue
            mx = _max_score(tasks[tid])
            ratio = min(1.0, max(0.0, base + progress + rng.uniform(-0.15, 0.15)))
            end = now - timedelta(days=day, hours=rng.randint(1, 10))
            db.add(
                Attempt(
                    user_id=user.id,
                    task_id=tid,
                    mode="practice",
                    status="submitted",
                    started_at=end - timedelta(minutes=rng.randint(4, 15)),
                    submitted_at=end,
                    raw_score=round(ratio * mx),
                    max_score=mx,
                )
            )
            count += 1
        if rng.random() < 0.3:
            tid, kind = rng.choice(KI_TASKS)
            if tid in tasks:
                score = min(5, max(1, round(2.5 + progress * 5 + rng.uniform(-1, 1))))
                _ki_submission(db, user, tid, kind, score, now - timedelta(days=day, hours=2), rng)
                count += 1
    if db.get(ExamSetRow, SIM_SET):
        for day, raw in ((20, 15), (6, 21)):
            end = now - timedelta(days=day)
            db.add(
                ExamSession(
                    user_id=user.id,
                    exam_set_id=SIM_SET,
                    status="finished",
                    task_ids=[],
                    started_at=end - timedelta(minutes=53),
                    finished_at=end,
                    raw_score=raw,
                    max_score=35,
                )
            )
    db.commit()
    return count


def _max_score(task: TaskRow) -> int:
    return Task.model_validate(task.content).max_score() or 1


def _ki_submission(db, user, tid, kind, score, end, rng) -> None:
    a = Attempt(
        user_id=user.id, task_id=tid, mode="practice", started_at=end - timedelta(minutes=25)
    )
    db.add(a)
    db.flush()
    s = Submission(
        attempt_id=a.id,
        kind=kind,
        text="Demo" if kind == "writing" else None,
        transcript="Demo" if kind == "speaking" else None,
        status="done",
        created_at=end - timedelta(minutes=1),
        finished_at=end,
    )
    db.add(s)
    db.flush()
    f = Feedback(submission_id=s.id, score=score, criteria={}, provider="demo")
    db.add(f)
    db.flush()
    pool = WRITING_ERRORS if kind == "writing" else SPEAKING_ERRORS
    for cat in rng.sample(pool, k=min(len(pool), rng.randint(1, 3))):
        db.add(
            ErrorAnnotation(
                feedback_id=f.id, start=0, end=4, category=cat, source="llm", original="Demo"
            )
        )


def main(argv: list[str]) -> int:
    if not get_settings().demo_mode:
        print("Nur mit DEMO_MODE=true erlaubt.", file=sys.stderr)
        return 2
    if len(argv) != 1:
        print("Aufruf: python -m app.progress.demo_data <email>", file=sys.stderr)
        return 2
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == argv[0].strip().lower()))
        if user is None:
            print("Kein Konto mit dieser E-Mail. Bitte zuerst registrieren.", file=sys.stderr)
            return 1
        n = add_demo_data(db, user)
        print(f"Demo-Daten hinzugefügt: {n} Ergebnisse, 2 Simulationen.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
