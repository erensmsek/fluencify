"""P24-T02 (A4, P12): demo öğretmeninin quizleri ve geçmiş bir canlı oturum.

- "Konnektoren – Wiederholung" (6 soru): 3 gün önce sınıfla oynandı → önizlemede "Letzte Runden"
  (sıralama + soru başına doğru oranı). Demoda yeniden canlı başlatılabilir.
- "Wortschatz B2" (6 soru): henüz oynanmadı.

Sorular mevcut bankadan (`questions.resolve`); içerik eksikse ilk adaylarla tamamlanır.
Sabit tohum: her sıfırlamada aynı sonuç.
"""

from __future__ import annotations

import random
from datetime import timedelta

from sqlalchemy.orm import Session

from app.demo.seed import DemoUsers
from app.quiz import questions as qbank
from app.quiz.models import Quiz, QuizRun

SEED = 12
SIZE = 6
KONNEKTOREN = [
    "ex-gap-select:i1:g1",
    "ex-gap-select:i1:g2",
    "ex-gap-select:i1:g3",
    "ex-gap-select:i1:g4",
    "ex-les1:i1:g4",
    "les1-0002:i1:g4",
]
WORTSCHATZ = [
    "les1-0002:i1:g1",
    "les1-0002:i1:g2",
    "les1-0002:i1:g3",
    "les1-0002:i1:g5",
    "ex-les1:i1:g1",
    "ex-les1:i1:g3",
]
# Takma adlar (sınıftaki kurgusal öğrenciler + Deniz) ve yaklaşık başarıları
SPIELER = [
    ("Mira", 0.9),
    ("Elif", 0.82),
    ("Deniz", 0.8),
    ("Zeynep", 0.75),
    ("Can", 0.7),
    ("Selin", 0.66),
    ("Noah", 0.6),
    ("Jonas", 0.52),
    ("Paul", 0.45),
]


def _questions(db: Session, keys: list[str], exclude: set[str]) -> list[dict]:
    """Bilinen anahtarlar; eksik kalırsa bankadaki ilk adaylarla SIZE'a tamamlanır."""
    out: list[dict] = []
    for key in keys:
        try:
            out += qbank.resolve(db, [key])
        except KeyError:
            continue
    have = {q["key"] for q in out} | exclude
    for _, q in qbank.candidate_questions(db):
        if len(out) >= SIZE:
            break
        if q["key"] not in have:
            out.append(q)
            have.add(q["key"])
    return out[:SIZE]


def _run(quiz: Quiz, rng: random.Random) -> tuple[list[dict], list[dict]]:
    """Canlı oturumla aynı puan kuralı: doğru cevap 500 + kalan süre oranı × 500."""
    scores = {name: 0 for name, _ in SPIELER}
    correct = {name: 0 for name, _ in SPIELER}
    stats = []
    for q in quiz.questions:
        difficulty = rng.uniform(-0.1, 0.3)
        right = 0
        for name, skill in SPIELER:
            if rng.random() < max(0.1, min(0.97, skill - difficulty)):
                left = rng.uniform(0.25, 0.85)
                scores[name] += 500 + round(500 * left)
                correct[name] += 1
                right += 1
        stats.append(
            {
                "key": q["key"],
                "prompt": q["prompt"],
                "correct": right,
                "answered": len(SPIELER) - rng.randint(0, 1),
                "players": len(SPIELER),
            }
        )
    order = sorted(scores, key=lambda n: (-scores[n], n.lower()))
    board = [
        {"rank": i + 1, "nickname": n, "score": scores[n], "correct": correct[n]}
        for i, n in enumerate(order)
    ]
    return board, stats


def seed_demo(db: Session, users: DemoUsers) -> dict | None:
    teacher = users.lehrkraft
    if teacher is None:
        return None
    rng = random.Random(SEED)
    now = users.now

    konnektoren = _questions(db, KONNEKTOREN, set())
    wortschatz = _questions(db, WORTSCHATZ, {q["key"] for q in konnektoren})
    made = []
    run = None
    if konnektoren:
        q1 = Quiz(
            teacher_id=teacher.id,
            title="Konnektoren – Wiederholung",
            question_seconds=20,
            questions=konnektoren,
            created_at=now - timedelta(days=4),
        )
        db.add(q1)
        db.flush()
        board, stats = _run(q1, rng)
        start = now - timedelta(days=3, hours=2)
        run = QuizRun(
            quiz_id=q1.id,
            started_at=start,
            finished_at=start + timedelta(minutes=9),
            leaderboard=board,
            question_stats=stats,
        )
        db.add(run)
        made.append(q1.title)
    if wortschatz:
        q2 = Quiz(
            teacher_id=teacher.id,
            title="Wortschatz B2",
            question_seconds=25,
            questions=wortschatz,
            created_at=now - timedelta(days=1),
        )
        db.add(q2)
        made.append(q2.title)
    db.flush()
    return {"quizze": made, "runden": 1 if run else 0}
