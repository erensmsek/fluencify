"""Tahmini TestDaF puanı (P06-T04, docs/02 §9).

Resmi puan Rasch modeli ve test eşitlemesiyle hesaplanır; burada şeffaf bir doğrusal tahmin
yapılır. Arayüz bunu her zaman "Schätzung – kein offizielles TestDaF-Ergebnis" notuyla gösterir.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Literal

Tdn = Literal["unter3", "3", "4", "5"]

# Dijital skala (0–20) → TDN: 0–4 unter 3, 5–9 TDN 3, 10–15 TDN 4, 16–20 TDN 5
_DIGITAL_BANDS: tuple[tuple[int, Tdn], ...] = ((16, "5"), (10, "4"), (5, "3"))
# Kâğıt LV/HV: doğru oranı eşikleri (P16'da gözden geçirilecek)
_PAPER_BANDS: tuple[tuple[float, Tdn], ...] = ((0.80, "5"), (0.60, "4"), (0.40, "3"))


@dataclass(frozen=True)
class Estimate:
    method: str
    scaled: int | None  # 0–20; kâğıt sürümde sayısal puan yok
    tdn: Tdn


def round_half_up(x: float) -> int:
    # Python'un round()'u banker yuvarlaması yapar (round(2.5) == 2); burada 0,5 yukarı gider.
    return int(Decimal(str(x)).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def _ratio(raw: float, max_score: float) -> float:
    if max_score <= 0:
        return 0.0
    return min(1.0, max(0.0, raw / max_score))


def tdn_for_scaled(scaled: int) -> Tdn:
    for low, band in _DIGITAL_BANDS:
        if scaled >= low:
            return band
    return "unter3"


def linear_v1(raw: float, max_score: float) -> Estimate:
    """Lesen/Hören (dijital): skaliert = round(20 × doğru oranı)."""
    scaled = round_half_up(20 * _ratio(raw, max_score))
    return Estimate("linear_v1", scaled, tdn_for_scaled(scaled))


def papier_linear_v1(raw: float, max_score: float) -> Estimate:
    """Kâğıt LV/HV: yalnızca TDN tahmini (sayısal puan yok)."""
    r = _ratio(raw, max_score)
    band: Tdn = "unter3"
    for low, b in _PAPER_BANDS:
        if r >= low:
            band = b
            break
    return Estimate("papier_linear_v1", None, band)


def writing_scaled(scores: list[float]) -> Estimate:
    """Schreiben: 2 görev × 0–5 = 0–10 → ×2 = 0–20 (eksik görev 0 sayılır)."""
    total = sum(max(0.0, min(5.0, s)) for s in scores[:2])
    scaled = round_half_up(total * 2)
    return Estimate("schreiben_v1", scaled, tdn_for_scaled(scaled))


def speaking_scaled(scores: list[float]) -> Estimate:
    """Sprechen: puanlanan görevler × 0–5, çözülen görev sayısına oranlanıp 0–20'ye ölçeklenir."""
    if not scores:
        return Estimate("sprechen_v1", 0, "unter3")
    mean = sum(max(0.0, min(5.0, s)) for s in scores) / len(scores)
    scaled = round_half_up(mean / 5 * 20)
    return Estimate("sprechen_v1", scaled, tdn_for_scaled(scaled))


def estimate(method: str, raw: float, max_score: float) -> Estimate:
    """Sınav setinin `score_estimate` alanına göre otomatik puanlanan bölüm tahmini."""
    if method == "papier_linear_v1":
        return papier_linear_v1(raw, max_score)
    return linear_v1(raw, max_score)
