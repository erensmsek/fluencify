"""Seviye blokları ve durma kuralı (P18-T01 tasarımı; saf fonksiyon, veritabanı yok).

Kural: Bir blokta ≥ %60 doğru → bir üst blok, < %40 → bir alt blok, arası → o seviyede durulur.
En fazla `MAX_BLOCKS` blok. Aynı seviyeye ikinci kez dönülmez:
- Üst seviye daha önce geçilemediyse → şimdiki seviyede durulur.
- Alt seviye daha önce geçildiyse → alt seviyede durulur.
Bankada daha üst seviye yoksa ve en üst blok geçildiyse sonuç o seviyedir ve
`ceiling_reached = True` olur ("mindestens A2" gibi gösterilir).
En alt seviyede de geçilemezse sonuç bir alt seviye (A1'in altı yok → A1).
"""

from __future__ import annotations

from dataclasses import dataclass

from app.placement.bank import LEVELS

MAX_BLOCKS = 4
UP_THRESHOLD = 0.6
DOWN_THRESHOLD = 0.4


@dataclass(frozen=True)
class BlockResult:
    level: str
    correct: int
    total: int

    @property
    def ratio(self) -> float:
        return self.correct / self.total if self.total else 0.0


@dataclass(frozen=True)
class Decision:
    next_level: str | None = None  # None → test bitti
    result_level: str | None = None
    ceiling_reached: bool = False


def _neighbor(level: str, available: list[str], step: int) -> str | None:
    idx = LEVELS.index(level) + step
    while 0 <= idx < len(LEVELS):
        if LEVELS[idx] in available:
            return LEVELS[idx]
        idx += step
    return None


def decide(blocks: list[BlockResult], available: list[str]) -> Decision:
    if not blocks:
        raise ValueError("en az bir blok sonucu gerekli")
    last = blocks[-1]
    level = last.level
    earlier = {b.level: b for b in blocks[:-1]}
    budget_left = len(blocks) < MAX_BLOCKS

    if last.ratio >= UP_THRESHOLD:
        up = _neighbor(level, available, +1)
        if up is None:
            return Decision(result_level=level, ceiling_reached=level != LEVELS[-1])
        if up in earlier or not budget_left:
            return Decision(result_level=level)
        return Decision(next_level=up)

    if last.ratio < DOWN_THRESHOLD:
        down = _neighbor(level, available, -1)
        if down is None:
            idx = LEVELS.index(level)
            return Decision(result_level=LEVELS[max(idx - 1, 0)])
        if down in earlier or not budget_left:
            return Decision(result_level=down)
        return Decision(next_level=down)

    return Decision(result_level=level)
