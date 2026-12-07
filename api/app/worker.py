"""Arka plan işçisi (worker).

P04'ten itibaren `submissions` tablosundaki `queued` kayıtları
`SELECT ... FOR UPDATE SKIP LOCKED` ile alıp yazma/konuşma değerlendirmesi yapacak.
Şimdilik yalnızca canlı olduğunu loglayan bir döngüdür.
"""

import logging
import signal
import time

from app.core.config import get_settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s [worker] %(message)s")
log = logging.getLogger("worker")

_running = True


def _stop(signum: int, _frame: object) -> None:
    global _running
    log.info("Signal %s empfangen, Worker wird beendet.", signum)
    _running = False


def process_next_job() -> bool:
    """Sıradaki işi işler. İş yoksa False döner. (P04-T04'te doldurulacak.)"""
    return False


def main() -> None:
    signal.signal(signal.SIGTERM, _stop)
    signal.signal(signal.SIGINT, _stop)
    poll = get_settings().worker_poll_seconds
    log.info("Worker gestartet (Abfrageintervall %.1f s).", poll)
    idle_ticks = 0
    while _running:
        if process_next_job():
            idle_ticks = 0
            continue
        idle_ticks += 1
        if idle_ticks % 150 == 1:  # ~5 dakikada bir canlılık logu
            log.info("Keine Aufträge – Worker wartet.")
        time.sleep(poll)
    log.info("Worker beendet.")


if __name__ == "__main__":
    main()
