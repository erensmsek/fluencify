"""Basit tekrar planı (P11-T02 vitrini): Leitner kutuları.

- Yeni kart kutu 0'dadır.
- "Gewusst": bir üst kutu; sonraki tekrar kutunun aralığı kadar sonra (1, 3, 7, 14, 30 gün).
- "Nochmal": kutu 0, kart hemen tekrar sırada (oturum içinde arayüz sona ekler).

Akıllı aralıklı tekrar (FSRS) sprint dışında; bkz. P23 §6.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from enum import StrEnum

INTERVAL_DAYS = {1: 1, 2: 3, 3: 7, 4: 14, 5: 30}
MAX_BOX = max(INTERVAL_DAYS)
# Bu kutu ve üstündeki kartlar "gelernt" sayılır (üç kez art arda bilindi).
LEARNED_BOX = 3


class Result(StrEnum):
    GEWUSST = "gewusst"
    NOCHMAL = "nochmal"


def next_state(box: int, result: Result, now: datetime) -> tuple[int, datetime]:
    """(yeni kutu, sonraki tekrar zamanı)."""
    if result == Result.NOCHMAL:
        return 0, now
    new_box = min(box + 1, MAX_BOX)
    return new_box, now + timedelta(days=INTERVAL_DAYS[new_box])


def streak(days: set[date], today: date) -> int:
    """Bugün (veya bugün henüz çalışılmadıysa dün) biten art arda çalışma günü sayısı."""
    day = today if today in days else today - timedelta(days=1)
    count = 0
    while day in days:
        count += 1
        day -= timedelta(days=1)
    return count
