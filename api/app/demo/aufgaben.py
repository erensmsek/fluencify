"""P24: demo verisi hangi görevleri kullanır?

Demo verileri ilk olarak örnek görevlerle (`content/_examples`, id'ler `ex-…`) yazıldı. Demo
bilgisayarında `CONTENT_INCLUDE_EXAMPLES=false` olunca bu görevler yüklenmez; o zaman aynı
tipteki gerçek B2 görevi (`les1-0002`, `hoe4-0002`, `sch2-0002` …) kullanılır.
"""

from __future__ import annotations

import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.content.models import ExamSetRow, TaskRow

# Örnek simülasyon → gerçek simülasyon
SIM_ERSATZ = {"ex-lesen-sim": "lesen-sim-01", "ex-kurz-sim": "lesen-sim-01"}


def ersatz_ids(task_id: str) -> list[str]:
    """`ex-les1` → [`ex-les1`, `les1-0002`, `les1-0001`, `les1-0003`] (önce B2)."""
    m = re.fullmatch(r"ex-([a-z]+\d)", task_id)
    if not m:
        return [task_id]
    base = m.group(1)
    return [task_id] + [f"{base}-{n}" for n in ("0002", "0001", "0003")]


def demo_aufgabe(db: Session, task_id: str) -> str | None:
    """Var olan (etkin) ilk görev: örnek görev yüklüyse o, değilse aynı tipteki gerçek görev."""
    for cand in ersatz_ids(task_id):
        row = db.get(TaskRow, cand)
        if row is not None and row.active:
            return cand
    return None


def demo_simulation(db: Session, set_id: str) -> ExamSetRow | None:
    for cand in (set_id, SIM_ERSATZ.get(set_id)):
        if cand is None:
            continue
        es = db.get(ExamSetRow, cand)
        if es is not None and es.active:
            # Simülasyonun bütün görevleri yüklü olmalı (format incelemesi bitmemişse eksik olabilir)
            have = set(db.scalars(select(TaskRow.id).where(TaskRow.id.in_(es.task_ids))))
            if all(t in have for t in es.task_ids):
                return es
    return None
