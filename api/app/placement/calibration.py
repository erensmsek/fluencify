"""Seviye testi kalibrasyonu (P18-T06).

Seviyesi bilinen kişiler testi kendi hesaplarıyla çözer. Bu komut, her kişinin son bitmiş testini
bilinen seviyeyle karşılaştırır ve Devir notlarına yapıştırılacak İSİMSİZ bir tablo üretir.

Girdi (stdin), CSV: `email,bekannt` – e-posta adresleri yalnızca eşleştirme için kullanılır,
çıktıda görünmez. Dosyayı repoya koymayın; kökteki `tmp/` klasörü git'e girmez:

    docker compose exec -T api python -m app.placement.calibration < tmp/kalibrasyon.csv

Kabul (P18-T06): kişilerin ≥ %80'inde sonuç bilinen seviyeden en fazla bir seviye uzakta,
ortalama süre ≤ 15 dk, en az 8 kişi.
"""

from __future__ import annotations

import csv
import io
import sys
from collections import defaultdict
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.models import User
from app.core.db import SessionLocal
from app.placement.bank import LEVELS, get_bank
from app.placement.models import PlacementAnswer, PlacementAttempt

MIN_PEOPLE = 8
MIN_WITHIN_ONE = 0.8
MAX_AVG_MINUTES = 15.0


class CalibrationError(Exception):
    pass


@dataclass(frozen=True)
class Row:
    person: int  # 1, 2, … (isimsiz)
    known: str
    result: str | None  # None: bitmiş test yok
    ceiling: bool = False
    minutes: float | None = None
    answered: int = 0

    @property
    def diff(self) -> int | None:
        if self.result is None:
            return None
        return LEVELS.index(self.result) - LEVELS.index(self.known)


@dataclass(frozen=True)
class Summary:
    people: int  # bitmiş testi olan kişi
    missing: int  # listede olup testi bitmemiş kişi
    exact: int
    within_one: int
    avg_minutes: float | None

    @property
    def within_one_ratio(self) -> float:
        return self.within_one / self.people if self.people else 0.0

    @property
    def passed(self) -> bool:
        return (
            self.people >= MIN_PEOPLE
            and self.within_one_ratio >= MIN_WITHIN_ONE
            and self.avg_minutes is not None
            and self.avg_minutes <= MAX_AVG_MINUTES
        )


def parse_known(text: str) -> dict[str, str]:
    """CSV (`email,bekannt`) → {email: seviye}. Başlık satırı ve boş satırlar atlanır."""
    known: dict[str, str] = {}
    for n, rec in enumerate(csv.reader(io.StringIO(text)), 1):
        if not rec or not "".join(rec).strip() or rec[0].strip().startswith("#"):
            continue
        if len(rec) < 2:
            raise CalibrationError(f"Zeile {n}: erwartet 'email,niveau'")
        email, level = rec[0].strip().lower(), rec[1].strip().upper()
        if email == "email":
            continue
        if level not in LEVELS:
            raise CalibrationError(f"Zeile {n}: unbekanntes Niveau '{rec[1].strip()}' (A1–C1)")
        known[email] = level
    return known


def summarize(rows: list[Row]) -> Summary:
    done = [r for r in rows if r.result is not None]
    minutes = [r.minutes for r in done if r.minutes is not None]
    return Summary(
        people=len(done),
        missing=len(rows) - len(done),
        exact=sum(r.diff == 0 for r in done),
        within_one=sum(abs(r.diff) <= 1 for r in done if r.diff is not None),
        avg_minutes=round(sum(minutes) / len(minutes), 1) if minutes else None,
    )


def collect(db: Session, known: dict[str, str]) -> tuple[list[Row], list]:
    """Her kişinin son bitmiş testi; ayrıca madde istatistiği için o denemelerin id'leri."""
    rows: list[Row] = []
    attempt_ids = []
    for person, (email, level) in enumerate(known.items(), 1):
        user = db.scalar(select(User).where(User.email == email))
        attempt = None
        if user is not None:
            attempt = db.scalar(
                select(PlacementAttempt)
                .where(PlacementAttempt.user_id == user.id, PlacementAttempt.status == "finished")
                .order_by(PlacementAttempt.finished_at.desc())
                .limit(1)
            )
        if attempt is None:
            rows.append(Row(person, level, None))
            continue
        answered = db.scalars(
            select(PlacementAnswer).where(PlacementAnswer.attempt_id == attempt.id)
        ).all()
        # Süre: test başlangıcından son cevaba (yarıda bırakılıp sonra sürdürüldüyse uzun görünür).
        times = sorted(a.answered_at for a in answered)
        minutes = round((times[-1] - attempt.started_at).total_seconds() / 60, 1) if times else None
        rows.append(
            Row(
                person, level, attempt.result_level, attempt.ceiling_reached, minutes, len(answered)
            )
        )
        attempt_ids.append(attempt.id)
    return rows, attempt_ids


def item_report(db: Session, attempt_ids: list) -> list[tuple[str, str, int, int]]:
    """Maddeler: (id, seviye, doğru, toplam); herkesin doğru ya da herkesin yanlış yaptığı
    maddeler (en az 3 cevap) düzeltme adayıdır."""
    if not attempt_ids:
        return []
    stats: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for a in db.scalars(select(PlacementAnswer).where(PlacementAnswer.attempt_id.in_(attempt_ids))):
        stats[a.item_id][0] += int(a.correct)
        stats[a.item_id][1] += 1
    bank = get_bank()
    out = []
    for item_id, (correct, total) in stats.items():
        item = bank.by_id(item_id)
        if total >= 3 and correct in (0, total):
            out.append((item_id, item.level if item else "?", correct, total))
    return sorted(out, key=lambda r: (LEVELS.index(r[1]) if r[1] in LEVELS else 9, r[0]))


def render(rows: list[Row], summary: Summary, flagged: list[tuple[str, str, int, int]]) -> str:
    lines = [
        "| Person | bekannt | Test | Abstand | Dauer (min) | Fragen |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        if r.result is None:
            lines.append(f"| {r.person} | {r.known} | – (nicht beendet) | – | – | – |")
            continue
        res = f"{r.result}{' (Decke)' if r.ceiling else ''}"
        sign = f"{r.diff:+d}" if r.diff else "0"
        mins = f"{r.minutes:.1f}" if r.minutes is not None else "–"
        lines.append(f"| {r.person} | {r.known} | {res} | {sign} | {mins} | {r.answered} |")
    ratio = round(summary.within_one_ratio * 100)
    lines += [
        "",
        f"- Personen mit beendetem Test: {summary.people} (Ziel ≥ {MIN_PEOPLE}), "
        f"ohne Test: {summary.missing}",
        f"- Genau getroffen: {summary.exact}, höchstens eine Stufe daneben: {summary.within_one} "
        f"({ratio} %, Ziel ≥ {round(MIN_WITHIN_ONE * 100)} %)",
        f"- Durchschnittliche Dauer: {summary.avg_minutes if summary.avg_minutes is not None else '–'} "
        f"min (Ziel ≤ {MAX_AVG_MINUTES:g})",
        f"- Ergebnis: {'BESTANDEN' if summary.passed else 'NICHT BESTANDEN'}",
    ]
    if flagged:
        lines += ["", "Auffällige Items (alle richtig oder alle falsch, ≥ 3 Antworten):"]
        lines += [f"- {i} ({lv}): {c}/{t} richtig" for i, lv, c, t in flagged]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    text = sys.stdin.read()
    try:
        known = parse_known(text)
    except CalibrationError as exc:
        print(f"Fehler: {exc}", file=sys.stderr)
        return 2
    if not known:
        print("Keine Personen in der Eingabe (CSV: email,bekannt).", file=sys.stderr)
        return 2
    with SessionLocal() as db:
        rows, attempt_ids = collect(db, known)
        print(render(rows, summarize(rows), item_report(db, attempt_ids)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
