"""İlerleme özetinin saf hesapları (P06-T05). Veritabanı sorguları router'dadır."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime

from app.content.task_type_rules import task_type_name
from app.exams.score_estimate import round_half_up, tdn_for_scaled
from app.progress.schemas import SeriesPoint, SkillSummary, TaskTypeStat

MAIN_SKILLS = ("lesen", "hoeren", "schreiben", "sprechen")
KI_SKILLS = frozenset({"schreiben", "sprechen"})
TREND_WINDOW = 5  # eğilim: son en çok 5 denemenin ortalaması − ondan önceki aynı sayıda deneme
WEAKEST = 3
# Tek bir denemenin çalışma süresine katkısı (ör. açık unutulan sekme) bununla sınırlanır.
MAX_ATTEMPT_SECONDS = 3600


@dataclass(frozen=True)
class Point:
    """Değerlendirilmiş tek bir deneme (Lesen/Hören) ya da gönderim (Schreiben/Sprechen)."""

    skill: str
    task_type: str
    at: datetime
    ratio: float  # 0–1
    ki_score: float | None = None  # 0–5 (KI-Einschätzung)


def _mean(xs: list[float]) -> float:
    return sum(xs) / len(xs)


def _scaled(ratio: float) -> int:
    return round_half_up(20 * ratio)


def trend(points: list[Point]) -> float | None:
    """Zamana göre sıralı noktalarda son grup ile önceki grubun 0–20 ölçeğinde farkı."""
    n = min(TREND_WINDOW, len(points) // 2)
    if n == 0:
        return None
    ordered = sorted(points, key=lambda p: p.at)
    recent = [p.ratio for p in ordered[-n:]]
    before = [p.ratio for p in ordered[-2 * n : -n]]
    return round(20 * (_mean(recent) - _mean(before)), 1)


def skill_summaries(points: list[Point]) -> list[SkillSummary]:
    by_skill: dict[str, list[Point]] = defaultdict(list)
    for p in points:
        by_skill[p.skill].append(p)
    skills = list(MAIN_SKILLS) + sorted(s for s in by_skill if s not in MAIN_SKILLS)
    out = []
    for s in skills:
        ps = by_skill.get(s, [])
        if not ps:
            out.append(
                SkillSummary(
                    skill=s,
                    count=0,
                    avg_ratio=None,
                    avg_ki_score=None,
                    scaled=None,
                    tdn=None,
                    trend=None,
                    last_at=None,
                )
            )
            continue
        ratio = _mean([p.ratio for p in ps])
        ki = [p.ki_score for p in ps if p.ki_score is not None]
        scaled = _scaled(ratio)
        out.append(
            SkillSummary(
                skill=s,
                count=len(ps),
                avg_ratio=round(ratio, 3),
                avg_ki_score=round(_mean(ki), 2) if s in KI_SKILLS and ki else None,
                scaled=scaled,
                tdn=tdn_for_scaled(scaled),
                trend=trend(ps),
                last_at=max(p.at for p in ps),
            )
        )
    return out


def daily_series(points: list[Point]) -> list[SeriesPoint]:
    groups: dict[tuple[date, str], list[float]] = defaultdict(list)
    for p in points:
        groups[(p.at.date(), p.skill)].append(p.ratio)
    return [
        SeriesPoint(date=d, skill=s, scaled=round(20 * _mean(v), 1), count=len(v))
        for (d, s), v in sorted(groups.items())
    ]


def task_type_stats(points: list[Point]) -> tuple[list[TaskTypeStat], list[TaskTypeStat]]:
    """Görev tipi bazında başarı ve en zayıf 3 tip (tam başarı hariç; eşitlikte çok deneme öne)."""
    groups: dict[str, list[Point]] = defaultdict(list)
    for p in points:
        groups[p.task_type].append(p)
    stats = [
        TaskTypeStat(
            task_type=tt,
            task_type_name=task_type_name(tt),
            skill=ps[0].skill,
            count=len(ps),
            ratio=round(_mean([p.ratio for p in ps]), 3),
        )
        for tt, ps in sorted(groups.items())
    ]
    weak = sorted((s for s in stats if s.ratio < 1), key=lambda s: (s.ratio, -s.count))
    return stats, weak[:WEAKEST]


def attempt_seconds(start: datetime, end: datetime | None) -> int:
    if end is None or end <= start:
        return 0
    return int(min((end - start).total_seconds(), MAX_ATTEMPT_SECONDS))
