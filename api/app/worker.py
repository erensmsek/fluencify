"""Arka plan işçisi (worker, P04-T04).

`submissions` tablosundaki `queued` kayıtları `SELECT ... FOR UPDATE SKIP LOCKED` ile alır ve
`kind` alanına göre işleyiciye (writing/speaking) verir. Ayrıntılar: `app/submissions/queue.py`.
Birden fazla worker aynı anda güvenle çalışabilir (`docker compose up --scale worker=2`).
"""

import logging
import signal
import time

import app.models  # noqa: F401 – tüm tabloları kaydeder (yabancı anahtarlar çözülsün diye)
from app.core.config import get_settings
from app.core.db import SessionLocal
from app.submissions import queue

logging.basicConfig(level=logging.INFO, format="%(asctime)s [worker] %(message)s")
log = logging.getLogger("worker")

RECOVER_EVERY_SECONDS = 60.0

_running = True


def _stop(signum: int, _frame: object) -> None:
    global _running
    log.info("Signal %s empfangen, Worker wird beendet.", signum)
    _running = False


def process_next_job() -> bool:
    """Sıradaki işi işler. İş yoksa False döner."""
    with SessionLocal() as db:
        return queue.process_next_job(db)


def recover_stale_jobs() -> int:
    with SessionLocal() as db:
        n = queue.recover_stale_jobs(db)
        # Ses dosyaları kalıcı değildir: işlenmeden kalanlar da silinir (P05-T03).
        from app.submissions.speaking import purge_orphan_audio

        purge_orphan_audio(db)
        return n


def main() -> None:
    signal.signal(signal.SIGTERM, _stop)
    signal.signal(signal.SIGINT, _stop)
    poll = get_settings().worker_poll_seconds
    log.info("Worker gestartet (Abfrageintervall %.1f s).", poll)
    idle_ticks = 0
    last_recover = 0.0
    while _running:
        try:
            if time.monotonic() - last_recover >= RECOVER_EVERY_SECONDS:
                recover_stale_jobs()
                last_recover = time.monotonic()
            if process_next_job():
                idle_ticks = 0
                continue
        except Exception:  # ör. veritabanı kısa süre erişilemez: döngü durmamalı
            log.exception("Fehler in der Worker-Schleife")
        idle_ticks += 1
        if idle_ticks % 150 == 1:  # ~5 dakikada bir canlılık logu
            log.info("Keine Aufträge – Worker wartet.")
        time.sleep(poll)
    log.info("Worker beendet.")


if __name__ == "__main__":
    main()
