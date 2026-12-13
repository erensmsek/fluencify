"""P24-T02 (A4, P08): demo öğretmeninin sınıfı, ödevleri ve sonuçları.

Hikâye (P24-T01): "Frau Weber" (demo.lehrkraft) "TestDaF-Kurs B2" sınıfını yönetir; katılım kodu
sabit `B2KURS` (demoda canlı katılım için). Sınıfta 8 kurgusal öğrenci + "Deniz"
(demo.fortgeschritten). "Lena" (demo.lernende) üye değildir: demoda kodla katılabilir.

Ödevler (zaman `users.now`'a göre):
1. Lesen "Lernen in der Gruppe": süresi 7 gün önce doldu → çoğu "erledigt", biri "verspätet",
   biri "überfällig". En zor sorular tablosu dolu.
2. Schreiben "Jobben neben dem Studium": 2 gün önce doldu → KI-Einschätzung'lu gönderimler
   (kayıtlı geri bildirim, LLM çağrılmaz).
3. Hören "Lernen im Schlaf?": 4 gün sonra → yarısı yaptı, Deniz'de "Offen".
4. Prüfungssimulation (Lesen kısa): 10 gün sonra → henüz kimse (ödev listesinde çeşitlilik).
5. Sprechen "Wohnheim oder WG?" (`ex-spr2`): 2 gün sonra → 5 kayıt (Deniz dahil) transkript,
   konuşma ölçüleri ve KI-Einschätzung ile; anahtarsız demoda da tam görünür.

Bütün adlar kurgusal, e-postalar example.de. Sabit tohum: her sıfırlamada aynı veri.
"""

from __future__ import annotations

import random
import secrets
from datetime import timedelta

from sqlalchemy.orm import Session

from app.ai.speaking_rubric import SPEAKING_CRITERIA
from app.ai.speech_metrics import Word, compute_metrics
from app.attempts.models import Attempt
from app.attempts.router import grade_attempt
from app.attempts.scoring import solution_for
from app.auth.models import User
from app.classes.models import Assignment, ClassMember, SchoolClass
from app.content.models import ExamSetRow, TaskRow
from app.content.schema import Task
from app.core.security import hash_password
from app.demo.seed import DemoUsers
from app.submissions.models import Feedback, SpeechMetricsRow, Submission

SEED = 24
CLASS_NAME = "TestDaF-Kurs B2"
JOIN_CODE = "B2KURS"

# (Ad, e-posta yerel kısmı, yetenek 0–1)
STUDENTS = [
    ("Mira Hoffmann", "mira.hoffmann", 0.86),
    ("Can Demir", "can.demir", 0.72),
    ("Elif Yıldız", "elif.yildiz", 0.8),
    ("Jonas Becker", "jonas.becker", 0.55),
    ("Selin Arslan", "selin.arslan", 0.66),
    ("Paul Wagner", "paul.wagner", 0.48),
    ("Zeynep Aydın", "zeynep.aydin", 0.74),
    ("Noah Schulz", "noah.schulz", 0.6),
]
DENIZ_ABILITY = 0.78

# Özgün örnek metinler (SCH-2 "Jobben neben dem Studium"), farklı seviyelerde.
WRITING = [
    (
        4,
        "Der Text und die Grafik beschäftigen sich mit der Frage, wie viele Studierende neben dem "
        "Studium arbeiten. Laut der Grafik ist der Anteil der Studierenden mit Nebenjob zwischen 2014 "
        "und 2026 insgesamt gestiegen: Bei den Bachelorstudierenden von 58 auf 68 Prozent, bei den "
        "Masterstudierenden von 64 auf 74 Prozent. Nur im Jahr 2020 ist der Anteil deutlich gesunken, "
        "weil wegen der Pandemie viele Cafés und Restaurants geschlossen waren. Im Text wird erklärt, "
        "dass viele Studierende arbeiten müssen, um Miete und Lebensmittel zu bezahlen. Andere wollen "
        "Berufserfahrung sammeln. Allerdings brauchen Studierende, die mehr als fünfzehn Stunden pro "
        "Woche arbeiten, oft länger für ihr Studium.",
        "Inhalt und Grafik werden vollständig und gut verknüpft wiedergegeben. Die Gliederung ist klar. "
        "Einige Wiederholungen (z. B. „arbeiten“) – variieren Sie den Wortschatz.",
    ),
    (
        3,
        "In der Grafik sieht man die Studierenden mit Nebenjob von 2014 bis 2026. Die Master Studenten "
        "arbeiten mehr als die Bachelor Studenten. Im 2020 es gibt weniger Jobs, weil die Pandemie war. "
        "Danach steigen die Zahlen wieder und 2026 arbeiten 74 Prozent von Master. Im Text steht, dass "
        "die Studierende das Geld für Miete brauchen. Manche wollen auch Kontakte für den Beruf. Aber "
        "wenn man viel arbeitet, das Studium dauert länger und man hat Stress.",
        "Die wichtigsten Informationen sind vorhanden, aber die Verknüpfung von Text und Grafik bleibt "
        "einfach. Achten Sie auf die Wortstellung im Nebensatz und nach „im Jahr 2020“.",
    ),
    (
        5,
        "Ob Café, Nachhilfe oder Hilfskraftstelle – für einen Großteil der Studierenden gehört ein "
        "Nebenjob zum Alltag. Die Grafik verdeutlicht, dass der Anteil der Erwerbstätigen in beiden "
        "Studienphasen seit 2014 kontinuierlich zugenommen hat; lediglich 2020 ist ein Einbruch zu "
        "erkennen, der sich auf die pandemiebedingten Schließungen zurückführen lässt. Masterstudierende "
        "jobben dabei durchgängig häufiger als Bachelorstudierende, zuletzt 74 gegenüber 68 Prozent. Der "
        "Text nennt als Hauptgrund die gestiegenen Lebenshaltungskosten, weist aber auch auf "
        "Kehrseiten hin: Wer mehr als fünfzehn Wochenstunden arbeitet, verlängert sein Studium häufig.",
        "Sehr präzise und gut strukturierte Zusammenfassung mit treffenden Konnektoren. Text und Grafik "
        "sind souverän miteinander verbunden.",
    ),
]


# Özgün örnek konuşma transkriptleri (SPR-2 "Wohnheim oder WG?"), farklı seviyelerde.
SPEAKING = [
    (
        4,
        "Also Jonas, ich verstehe, dass du unsicher bist. Das Wohnheim ist natürlich billiger, "
        "nur zweihundertachtzig Euro, und du bist sofort am Campus. Gerade im ersten Semester "
        "lernst du dort schnell andere Studierende kennen. Die WG in der Innenstadt kostet mehr "
        "und du brauchst zwanzig Minuten mit der Straßenbahn. Dafür wohnst du mit Berufstätigen "
        "zusammen, da ist es vielleicht ruhiger. An deiner Stelle würde ich trotzdem das Wohnheim "
        "nehmen, weil du Geld sparst und am Anfang Kontakte wichtig sind.",
        "Situation und Rolle gut getroffen, Vor- und Nachteile klar abgewogen, flüssig gesprochen.",
    ),
    (
        3,
        "Ja also äh das Wohnheim ist billig und nah an der Uni. Die WG ist teuer, äh "
        "dreihundertneunzig Euro. Aber in der Stadt gibt es mehr Cafés und so. Ich glaube "
        "das Wohnheim ist besser für dich, weil du kannst zu Fuß gehen und du sparst Geld. "
        "Aber im Wohnheim ist es manchmal laut.",
        "Die wichtigsten Punkte sind da, die Begründung bleibt kurz. Achten Sie auf die "
        "Wortstellung nach „weil“.",
    ),
    (
        5,
        "Hm, gute Frage, Jonas. Wenn ich die beiden Angebote vergleiche, spricht beim Wohnheim "
        "vor allem der Preis dafür, außerdem sparst du dir den Weg zur Uni. Andererseits darf man "
        "nicht unterschätzen, dass man in einer WG mit Berufstätigen eher Ruhe zum Lernen hat und "
        "nebenbei die Stadt richtig kennenlernt. Trotzdem würde ich dir zum Wohnheim raten: Im "
        "ersten Semester ist es Gold wert, Kommilitonen direkt vor der Tür zu haben, und die "
        "gesparten hundertzehn Euro im Monat kannst du gut gebrauchen.",
        "Sehr differenzierte Abwägung mit treffenden Redemitteln; Empfehlung überzeugend begründet.",
    ),
]


def _pick_task(db: Session, preferred: list[str]) -> TaskRow | None:
    for tid in preferred:
        row = db.get(TaskRow, tid)
        if row is not None and row.active:
            return row
    return None


def _wrong(item, rng: random.Random):
    """Makul bir yanlış cevap; doğru/yanlışı yine gerçek puanlayıcı (grade_attempt) belirler."""
    sol = solution_for(item)
    options = [o.id for o in getattr(item, "options", None) or [] if getattr(o, "id", None)]
    if isinstance(sol, str) and options:
        return rng.choice([o for o in options if o != sol] or options)
    if isinstance(sol, dict) and sol:
        values = sorted({str(v) for v in sol.values()})
        out = dict(sol)
        key = rng.choice(sorted(out))
        others = [v for v in values if v != str(out[key])]
        out[key] = rng.choice(others) if others else None
        return out
    if isinstance(sol, list) and len(sol) > 1:
        return list(reversed(sol))
    return None


def _responses(
    task: Task, ability: float, difficulty: dict[str, float], rng: random.Random
) -> dict:
    out = {}
    for item in task.items:
        p = max(0.05, min(0.97, ability - difficulty.get(item.id, 0.0)))
        out[item.id] = solution_for(item) if rng.random() < p else _wrong(item, rng)
    return out


def _auto_attempt(db, user, row: TaskRow, assignment: Assignment, ability, difficulty, end, rng):
    task = Task.model_validate(row.content)
    attempt = Attempt(
        user_id=user.id,
        task_id=row.id,
        mode=assignment.mode,
        assignment_id=assignment.id,
        started_at=end - timedelta(minutes=rng.randint(9, 24)),
    )
    db.add(attempt)
    grade_attempt(attempt, task, _responses(task, ability, difficulty, rng))
    attempt.submitted_at = end


def _writing(db, user, row: TaskRow, assignment: Assignment, sample, end, rng):
    score, text, summary = sample
    # Arayüzdeki gibi: deneme /submit ile kapatılır, sonra gönderim oluşur.
    attempt = Attempt(
        user_id=user.id,
        task_id=row.id,
        mode=assignment.mode,
        assignment_id=assignment.id,
        started_at=end - timedelta(minutes=rng.randint(22, 30)),
        status="submitted",
        submitted_at=end,
        raw_score=0,
        max_score=0,
    )
    db.add(attempt)
    db.flush()
    sub = Submission(
        attempt_id=attempt.id,
        kind="writing",
        text=text,
        status="done",
        created_at=end,
        finished_at=end + timedelta(minutes=1),
    )
    db.add(sub)
    db.flush()
    db.add(
        Feedback(submission_id=sub.id, score=score, criteria={}, summary=summary, provider="demo")
    )


def _speaking(db, user, row: TaskRow, assignment: Assignment, sample, end, rng):
    """Kayıtlı konuşma teslimi: deneme (arayüzdeki gibi /submit ile kapalı) + transkript +
    gerçek fonksiyonla hesaplanmış konuşma ölçüleri + KI geri bildirimi. Ses dosyası yok."""
    score, transcript, summary = sample
    attempt = Attempt(
        user_id=user.id,
        task_id=row.id,
        mode=assignment.mode,
        assignment_id=assignment.id,
        started_at=end - timedelta(minutes=rng.randint(3, 6)),
        status="submitted",
        submitted_at=end,
        raw_score=0,
        max_score=0,
    )
    db.add(attempt)
    db.flush()
    words, t = [], 0.6
    for w in transcript.split():
        dur = 0.18 + 0.045 * len(w)
        words.append(Word(w, round(t, 2), round(t + dur, 2), 0.93))
        t += dur + (rng.uniform(0.6, 1.1) if w.endswith((".", ",")) else rng.uniform(0.05, 0.2))
    answer_seconds = Task.model_validate(row.content).timing.answer_seconds or 90
    metrics = compute_metrics(words, answer_seconds)
    sub = Submission(
        attempt_id=attempt.id,
        kind="speaking",
        transcript=transcript,
        duration_sec=round(t, 1),
        status="done",
        created_at=end + timedelta(seconds=5),
        finished_at=end + timedelta(seconds=40),
    )
    db.add(sub)
    db.flush()
    sm = SpeechMetricsRow.from_metrics(sub.id, metrics)
    sm.details = {
        **sm.details,
        "stt": {"provider": "demo", "model": "demo", "ms": 0},
        "words": [[w.text, w.start, w.end] for w in words],
    }
    db.add(sm)
    crit = {k: {"score": score, "comment": summary} for k in SPEAKING_CRITERIA}
    db.add(
        Feedback(submission_id=sub.id, score=score, criteria=crit, summary=summary, provider="demo")
    )


def seed_demo(db: Session, users: DemoUsers) -> dict | None:
    teacher = users.lehrkraft
    if teacher is None:
        return None
    rng = random.Random(SEED)
    now = users.now

    # Öğrenciler: giriş yapmazlar; tek bir rastgele şifre karması hepsine (hızlı, sabit süre).
    unusable = hash_password(secrets.token_urlsafe(24))
    students: list[tuple[User, float]] = []
    for name, local, ability in STUDENTS:
        u = User(email=f"{local}@example.de", password_hash=unusable, display_name=name)
        u.created_at = now - timedelta(days=40)
        db.add(u)
        students.append((u, ability))
    deniz = users.fortgeschritten
    students.insert(3, (deniz, DENIZ_ABILITY))

    klass = SchoolClass(teacher_id=teacher.id, name=CLASS_NAME, join_code=JOIN_CODE)
    klass.created_at = now - timedelta(days=35)
    db.add(klass)
    db.flush()
    for i, (u, _) in enumerate(students):
        db.add(ClassMember(class_id=klass.id, user_id=u.id, joined_at=now - timedelta(days=34 - i)))

    lesen = _pick_task(db, ["ex-les1"])
    schreiben = _pick_task(db, ["ex-sch2"])
    hoeren = _pick_task(db, ["ex-hoe6", "ex-hoe7"])
    sim = db.get(ExamSetRow, "ex-kurz-sim")
    sprechen = _pick_task(db, ["ex-spr2", "ex-spr3"])

    def assignment(title, *, task=None, exam_set=None, mode="practice", start_days, due_days):
        a = Assignment(
            class_id=klass.id,
            title=title,
            task_id=task.id if task else None,
            exam_set_id=exam_set.id if exam_set else None,
            mode="exam" if exam_set else mode,
            starts_at=now - timedelta(days=start_days),
            due_at=now + timedelta(days=due_days),
            created_at=now - timedelta(days=start_days),
        )
        db.add(a)
        db.flush()
        return a

    made = 0
    # 1) Lesen: süresi doldu. Son öğrenci yapmadı (überfällig), sondan bir önceki geç teslim.
    if lesen:
        a = assignment("Lesen: Lernen in der Gruppe", task=lesen, start_days=12, due_days=-7)
        task = Task.model_validate(lesen.content)
        difficulty = {it.id: rng.uniform(-0.1, 0.35) for it in task.items}
        for i, (u, ability) in enumerate(students):
            if i == len(students) - 1:
                continue  # überfällig
            late = i == len(students) - 2
            end = now - timedelta(days=5 if late else rng.randint(8, 11), hours=rng.randint(1, 9))
            _auto_attempt(db, u, lesen, a, ability, difficulty, end, rng)
            made += 1

    # 2) Schreiben: KI-Einschätzung kayıtlı. 6 öğrenci (Deniz dahil).
    if schreiben:
        a = assignment(
            "Schreiben: Jobben neben dem Studium", task=schreiben, start_days=9, due_days=-2
        )
        writers = [s for s in students if s[1] >= 0.6][:6]
        for u, ability in writers:
            sample = WRITING[2] if ability >= 0.8 else WRITING[0] if ability >= 0.7 else WRITING[1]
            end = now - timedelta(days=rng.randint(3, 6), hours=rng.randint(1, 9))
            _writing(db, u, schreiben, a, sample, end, rng)
            made += 1

    # 3) Hören: açık; Deniz henüz yapmadı.
    if hoeren:
        a = assignment("Hören: Lernen im Schlaf?", task=hoeren, start_days=3, due_days=4)
        task = Task.model_validate(hoeren.content)
        difficulty = {it.id: rng.uniform(-0.05, 0.3) for it in task.items}
        for u, ability in [s for s in students if s[0] is not deniz][:5]:
            end = now - timedelta(days=rng.randint(0, 2), hours=rng.randint(1, 9))
            _auto_attempt(db, u, hoeren, a, ability, difficulty, end, rng)
            made += 1

    # 5) Sprechen: kayıtlı transkript + ölçüler + KI-Einschätzung; 5 öğrenci (Deniz dahil).
    if sprechen:
        a = assignment("Sprechen: Wohnheim oder WG?", task=sprechen, start_days=5, due_days=2)
        speakers = [s for s in students if s[0] is deniz] + [
            s for s in students if s[0] is not deniz and s[1] >= 0.55
        ][:4]
        for u, ability in speakers:
            sample = (
                SPEAKING[2] if ability >= 0.8 else SPEAKING[0] if ability >= 0.65 else SPEAKING[1]
            )
            end = now - timedelta(days=rng.randint(0, 3), hours=rng.randint(1, 9))
            _speaking(db, u, sprechen, a, sample, end, rng)
            made += 1

    # 4) Prüfungssimulation: yeni verildi, henüz kimse başlamadı.
    if sim:
        assignment("Prüfungssimulation Lesen (kurz)", exam_set=sim, start_days=1, due_days=10)

    db.flush()
    return {"klasse": CLASS_NAME, "code": JOIN_CODE, "lernende": len(students), "ergebnisse": made}
