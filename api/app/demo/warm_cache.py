"""Demo önbelleğini ısıtma (P07-T01).

Kullanım (yalnızca DEMO_MODE=true iken; internet ve API anahtarları gerekir):
    docker compose exec api python -m app.demo.warm_cache

`content/demo/answers.yaml`'daki her hazır cevap, gerçek worker işleyicisinden (LanguageTool,
Spracherkennung, LLM) bir kez geçirilir. DEMO_MODE'da gateway yanıtları ve transkriptler
`ai_cache`'e yazılır; demo sırasında aynı metin/ses gönderilince internet olmadan aynı geri bildirim
gelir. Geçici bir kullanıcı kullanılır ve sonunda silinir. İkinci çalıştırmada "neu im Cache: 0"
görünmelidir (her şey önbellekten).
"""

from __future__ import annotations

import shutil
import sys
import time

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.ai.cache import AiCacheRow
from app.attempts.models import Attempt
from app.auth.models import User
from app.content.models import TaskRow
from app.core.config import get_settings
from app.core.db import SessionLocal
from app.demo.answers import DemoAnswer, load_answers
from app.submissions import speaking
from app.submissions.models import STATUS_ANALYZING, STATUS_TRANSCRIBING, Submission
from app.submissions.queue import Handler, run_job

WARM_EMAIL = "warm-cache@demo.invalid"


def _cache_rows(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(AiCacheRow)) or 0


def _submission(db: Session, user: User, answer: DemoAnswer) -> Submission:
    attempt = Attempt(user_id=user.id, task_id=answer.task_id, mode="practice", status="submitted")
    db.add(attempt)
    db.flush()
    sub = Submission(attempt_id=attempt.id, kind=answer.kind, attempts_count=1)
    if answer.kind == "writing":
        sub.text = answer.text
        sub.status = STATUS_ANALYZING
    else:
        name = speaking.new_audio_name(answer.audio.suffix.lstrip("."))
        shutil.copyfile(answer.audio, speaking.audio_path(name))
        sub.audio_path = name
        sub.duration_sec = speaking.probe_duration(speaking.audio_path(name))
        sub.status = STATUS_TRANSCRIBING
    db.add(sub)
    db.commit()
    return sub


def warm(
    db: Session,
    answers: dict[str, DemoAnswer],
    handlers: dict[str, Handler] | None = None,
    log=print,
) -> list[dict]:
    """Her cevabı işler; sonuç listesi döner. Geçici kullanıcı her durumda silinir."""
    db.execute(delete(User).where(User.email == WARM_EMAIL))
    user = User(email=WARM_EMAIL, password_hash="!", display_name="Cache")
    db.add(user)
    db.commit()
    results = []
    try:
        for answer in answers.values():
            # Görev yüklü değilse (ör. CONTENT_INCLUDE_EXAMPLES=false iken `ex-…`) atlanır;
            # yoksa deneme kaydı yabancı anahtar hatasıyla bütün komutu düşürürdü (P24).
            if db.get(TaskRow, answer.task_id) is None:
                results.append(
                    {
                        "task_id": answer.task_id,
                        "kind": answer.kind,
                        "status": "skipped",
                        "error": None,
                        "score": None,
                        "new_cache_rows": 0,
                        "seconds": 0.0,
                    }
                )
                log(f"{answer.task_id} ({answer.kind}): übersprungen – Aufgabe nicht geladen")
                continue
            before = _cache_rows(db)
            t0 = time.monotonic()
            sub = _submission(db, user, answer)
            run_job(db, sub, handlers)
            db.refresh(sub)
            row = {
                "task_id": answer.task_id,
                "kind": answer.kind,
                "status": sub.status,
                "error": sub.error_code,
                "score": sub.feedback.score if sub.feedback else None,
                "new_cache_rows": _cache_rows(db) - before,
                "seconds": round(time.monotonic() - t0, 1),
            }
            results.append(row)
            log(
                f"{answer.task_id} ({answer.kind}): {row['status']}"
                + (f" [{row['error']}]" if row["error"] else f", Punktzahl {row['score']}")
                + f", neu im Cache: {row['new_cache_rows']}, {row['seconds']} s"
            )
    finally:
        db.rollback()
        db.execute(delete(User).where(User.id == user.id))
        db.commit()
    return results


def main(argv: list[str] | None = None) -> int:
    settings = get_settings()
    if not settings.demo_mode or not settings.ai_cache_enabled:
        print("Nur mit DEMO_MODE=true und AI_CACHE_ENABLED=true erlaubt.", file=sys.stderr)
        return 2
    answers = load_answers()
    if not answers:
        print("Keine Demo-Antworten gefunden (content/demo/answers.yaml).", file=sys.stderr)
        return 1
    with SessionLocal() as db:
        results = warm(db, answers)
    failed = [r for r in results if r["status"] != "done"]
    if failed:
        print(f"{len(failed)} Antwort(en) fehlgeschlagen.", file=sys.stderr)
        return 1
    print(f"Fertig: {len(results)} Antworten im Cache.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
