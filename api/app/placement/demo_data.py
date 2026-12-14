"""Seviye testi demo verisi (P24-T02, A6).

`seed_demo(db, users)`: "fortgeschritten" (Deniz) bitmiş bir seviye testiyle B2 olur:
A2 5/5 → B1 4/5 → B2 3/5 → C1 1/5 → sonuç B2. "lernende" (Lena) boş kalır: kayıttan sonra
seviye testi teklifini görür. Sabit maddeler ve sabit cevaplar: her çalıştırmada aynı veri.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.auth.models import User
from app.placement.bank import get_bank
from app.placement.engine import BlockResult, decide
from app.placement.models import PlacementAnswer, PlacementAttempt

# (seviye, doğru sayısı) – durma kuralı bu sırayı kendisi de üretir (aşağıda kontrol edilir).
DENIZ_BLOCKS: tuple[tuple[str, int], ...] = (("A2", 5), ("B1", 4), ("B2", 3), ("C1", 1))


def seed_demo(db: Session, users: dict[str, User], now: datetime | None = None) -> dict:
    user = users.get("fortgeschritten")
    if user is None:
        return {"placement_attempts": 0}
    now = now or datetime.now(UTC)
    bank = get_bank()
    started = now - timedelta(days=21)

    blocks: list[dict] = []
    answers: list[PlacementAnswer] = []
    results: list[BlockResult] = []
    for level, correct in DENIZ_BLOCKS:
        items = bank.items_for(level)[: bank.block_size]
        blocks.append({"level": level, "item_ids": [i.id for i in items]})
        for n, item in enumerate(items):
            right = n < correct
            option = (
                item.answer if right else next(o.id for o in item.options if o.id != item.answer)
            )
            answers.append(
                PlacementAnswer(
                    item_id=item.id,
                    level=level,
                    option_id=option,
                    correct=right,
                    answered_at=started + timedelta(seconds=30 * len(answers)),
                )
            )
        results.append(BlockResult(level, correct, len(items)))

    decision = decide(results, bank.levels())
    if decision.result_level is None:  # sıra durma kuralıyla uyuşmuyorsa veri yanlış kurulur
        raise ValueError("DENIZ_BLOCKS durma kuralıyla bitmiyor")

    attempt = PlacementAttempt(
        user_id=user.id,
        bank_id=bank.id,
        status="finished",
        blocks=blocks,
        result_level=decision.result_level,
        ceiling_reached=decision.ceiling_reached,
        started_at=started,
        finished_at=started + timedelta(seconds=30 * len(answers)),
    )
    db.add(attempt)
    db.flush()
    for a in answers:
        a.attempt_id = attempt.id
    db.add_all(answers)
    user.level = decision.result_level
    user.level_source = "placement"
    db.commit()
    return {"placement_attempts": 1, "level": decision.result_level}
