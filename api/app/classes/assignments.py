"""Ödevler (P08-T03): oluşturma, öğrenci durumu, denemelerin ödeve bağlanması.

Denemeler `attempts` modülünde, ödevden habersiz oluşturulur. Bir ödevi tamamlayan deneme şöyle
bulunur ve `attempts.assignment_id` ile bağlanır (ilk bulunduğunda, bir kez):

- Görev ödevi: öğrencinin o görevde, ödevin başlangıcından sonra teslim ettiği ilk deneme
  (ödev sınav modundaysa yalnızca sınav modundaki denemeler sayılır). Yazma/konuşma görevlerinde
  deneme `submitted` olmaz; teslim `submissions` kaydıdır (puan: KI-Einschätzung 0–5).
- Sınav seti ödevi: öğrencinin o sette, başlangıçtan sonra bitirdiği ilk sınav oturumu
  (oturumun denemeleri ödeve bağlanır).

Durum: `offen` · `ueberfaellig` (son tarih geçti, teslim yok) · `erledigt` · `verspaetet`
(son tarihten sonra teslim edildi).
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.attempts.models import Attempt, ItemResponse
from app.classes import anzeige
from app.classes.models import Assignment, ClassMember, SchoolClass
from app.content.models import ExamSetRow, TaskRow
from app.core.errors import AppError
from app.exams.models import ExamSession
from app.submissions.models import STATUS_DONE, STATUS_FAILED, Feedback, Submission

STATUS_OFFEN = "offen"
STATUS_UEBERFAELLIG = "ueberfaellig"
STATUS_ERLEDIGT = "erledigt"
STATUS_VERSPAETET = "verspaetet"
# Yazma/konuşma: teslim edildi ama KI değerlendirmesi sürüyor / başarısız (ör. anahtar yok)
STATUS_IN_BEWERTUNG = "in_bewertung"
STATUS_BEWERTUNG_FEHLER = "bewertung_fehler"

BEWERTUNG_LAEUFT = "laeuft"
BEWERTUNG_FEHLER = "fehler"
BEWERTUNG_FERTIG = "fertig"


@dataclass
class Completion:
    submitted_at: datetime
    raw_score: int | None
    max_score: int
    attempt_id: uuid.UUID | None = None
    exam_session_id: uuid.UUID | None = None
    submission_id: uuid.UUID | None = None
    ki_score: int | None = None  # yazma/konuşma: 0–5, arayüzde "KI-Einschätzung"
    # Yazma/konuşma: en son gönderimin değerlendirme durumu (laeuft | fehler | fertig)
    bewertung: str | None = None
    fehler_code: str | None = None  # ör. LLM_UNAVAILABLE, STT_UNAVAILABLE, NO_SPEECH


def _now() -> datetime:
    return datetime.now(UTC)


def create_assignment(
    db: Session,
    klass: SchoolClass,
    *,
    task_id: str | None,
    exam_set_id: str | None,
    mode: str,
    title: str | None,
    due_at: datetime | None,
) -> Assignment:
    if (task_id is None) == (exam_set_id is None):
        raise AppError(
            422, "ASSIGNMENT_TARGET", "Bitte genau eine Aufgabe oder einen Prüfungssatz wählen."
        )
    if task_id is not None:
        row = db.get(TaskRow, task_id)
        if row is None or not row.active:
            raise AppError(404, "TASK_NOT_FOUND", "Diese Aufgabe gibt es nicht.")
        default_title = row.title
    else:
        row = db.get(ExamSetRow, exam_set_id)
        if row is None:
            raise AppError(404, "EXAM_SET_NOT_FOUND", "Diesen Prüfungssatz gibt es nicht.")
        default_title = row.title
        mode = "exam"  # sınav seti her zaman sınav modunda çözülür
    if due_at is not None and due_at <= _now():
        raise AppError(422, "DUE_IN_PAST", "Die Abgabefrist muss in der Zukunft liegen.")
    assignment = Assignment(
        class_id=klass.id,
        title=(title or "").strip() or default_title[:150],
        task_id=task_id,
        exam_set_id=exam_set_id,
        mode=mode,
        due_at=due_at,
    )
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return assignment


def find_completion(
    db: Session, a: Assignment, user_id: uuid.UUID, *, link: bool = True
) -> Completion | None:
    """Öğrencinin bu ödevi tamamlayan teslimi (yoksa None). `link`: denemeyi ödeve bağla."""
    if a.task_id is not None:
        return _task_completion(db, a, user_id, link=link)

    session = db.scalars(
        select(ExamSession)
        .where(
            ExamSession.user_id == user_id,
            ExamSession.exam_set_id == a.exam_set_id,
            ExamSession.status == "finished",
            ExamSession.finished_at >= a.starts_at,
        )
        .order_by(ExamSession.finished_at)
        .limit(1)
    ).first()
    if session is None:
        return None
    if link:
        db.execute(
            update(Attempt)
            .where(Attempt.exam_session_id == session.id, Attempt.assignment_id.is_(None))
            .values(assignment_id=a.id)
        )
        db.commit()
    return Completion(
        session.finished_at, session.raw_score, session.max_score, exam_session_id=session.id
    )


def _task_completion(
    db: Session, a: Assignment, user_id: uuid.UUID, *, link: bool
) -> Completion | None:
    base = [
        Attempt.user_id == user_id,
        Attempt.task_id == a.task_id,
        # Başka bir ödeve bağlanmış deneme bu ödevi tamamlamaz
        (Attempt.assignment_id.is_(None)) | (Attempt.assignment_id == a.id),
    ]
    if a.mode == "exam":
        base.append(Attempt.mode == "exam")
    # (1) Otomatik puanlanan görevler: teslim edilmiş deneme
    attempt = db.scalars(
        select(Attempt)
        .where(*base, Attempt.status == "submitted", Attempt.submitted_at >= a.starts_at)
        .order_by(Attempt.submitted_at)
        .limit(1)
    ).first()
    # (2) Yazma/konuşma: denemeye ait ilk gönderim
    sub_row = db.execute(
        select(Submission, Attempt)
        .join(Attempt, Attempt.id == Submission.attempt_id)
        .where(*base, Submission.created_at >= a.starts_at)
        .order_by(Submission.created_at)
        .limit(1)
    ).first()

    # Kanıtlar: (a) ödeve uyan en erken gönderim, (b) en erken teslim edilmiş deneme. Yazma/
    # konuşma ekranı denemeyi önce /submit ile kapatır, sonra gönderimi oluşturur
    # (web/src/lib/writing.ts, speaking.ts): denemenin gönderimi varsa ölçü gönderimdir, puansız
    # deneme "Erledigt" sayılmaz. Birden fazla kanıt varsa en erkeni seçilir; böylece daha önce
    # tamamlanmış bir ödev, başka bir ödev için yapılan yeni denemeyi sahiplenmez.
    candidates: list[tuple[datetime, Submission | None, Attempt]] = []
    if sub_row is not None:
        candidates.append((sub_row[0].created_at, sub_row[0], sub_row[1]))
    if attempt is not None:
        own = db.scalars(
            select(Submission)
            .where(Submission.attempt_id == attempt.id)
            .order_by(Submission.created_at)
            .limit(1)
        ).first()
        when = min(attempt.submitted_at, own.created_at) if own else attempt.submitted_at
        candidates.append((when, own, attempt))
    if not candidates:
        return None
    submitted, sub, attempt = min(candidates, key=lambda c: c[0])
    if sub is not None:
        bewertung, fehler_code, score = _bewertung(db, attempt.id)
        completion = Completion(
            submitted,
            None,
            attempt.max_score,
            attempt_id=attempt.id,
            submission_id=sub.id,
            ki_score=score,
            bewertung=bewertung,
            fehler_code=fehler_code,
        )
    else:
        completion = Completion(
            attempt.submitted_at, attempt.raw_score, attempt.max_score, attempt_id=attempt.id
        )
    if link and attempt.assignment_id is None:
        attempt.assignment_id = a.id
        db.commit()
    return completion


def _bewertung(db: Session, attempt_id: uuid.UUID) -> tuple[str, str | None, int | None]:
    """Denemenin en son gönderimine göre (durum, hata kodu, KI puanı).

    - en son gönderim kuyrukta/işleniyor → "laeuft" (önceden bitmiş bir puan varsa yine gösterilir)
    - en son gönderim başarısız → "fehler" + kod (worker kendiliğinden tekrar denemez;
      öğrenci geri bildirim ekranında "Erneut versuchen" der)
    - tamamlandı → "fertig" + puan
    """
    latest = db.scalars(
        select(Submission)
        .where(Submission.attempt_id == attempt_id)
        .order_by(Submission.created_at.desc())
        .limit(1)
    ).first()
    score = db.scalar(
        select(Feedback.score)
        .join(Submission, Submission.id == Feedback.submission_id)
        .where(Submission.attempt_id == attempt_id, Submission.status == STATUS_DONE)
        .order_by(Submission.created_at.desc())
        .limit(1)
    )
    if latest is None or latest.status == STATUS_DONE:
        return BEWERTUNG_FERTIG, None, score
    if latest.status == STATUS_FAILED:
        return BEWERTUNG_FEHLER, latest.error_code, score
    return BEWERTUNG_LAEUFT, None, score


def status_for(a: Assignment, completion: Completion | None, now: datetime | None = None) -> str:
    now = now or _now()
    if completion is None:
        return STATUS_UEBERFAELLIG if a.due_at is not None and a.due_at < now else STATUS_OFFEN
    if completion.bewertung == BEWERTUNG_LAEUFT:
        return STATUS_IN_BEWERTUNG
    if completion.bewertung == BEWERTUNG_FEHLER:
        return STATUS_BEWERTUNG_FEHLER
    if a.due_at is not None and completion.submitted_at > a.due_at:
        return STATUS_VERSPAETET
    return STATUS_ERLEDIGT


def assignments_for_student(
    db: Session, user_id: uuid.UUID
) -> list[tuple[Assignment, SchoolClass]]:
    rows = db.execute(
        select(Assignment, SchoolClass)
        .join(SchoolClass, SchoolClass.id == Assignment.class_id)
        .join(ClassMember, ClassMember.class_id == SchoolClass.id)
        .where(ClassMember.user_id == user_id, Assignment.starts_at <= _now())
        .order_by(Assignment.due_at.is_(None), Assignment.due_at, Assignment.created_at)
    ).all()
    return [(a, c) for a, c in rows]


def target_info(db: Session, a: Assignment) -> dict:
    if a.task_id is not None:
        row = db.get(TaskRow, a.task_id)
        return {
            "kind": "task",
            "id": a.task_id,
            "title": row.title if row else a.task_id,
            "skill": row.skill if row else None,
            "task_type": row.task_type if row else None,
            "level": row.level if row else None,
        }
    row = db.get(ExamSetRow, a.exam_set_id)
    return {
        "kind": "exam_set",
        "id": a.exam_set_id,
        "title": row.title if row else a.exam_set_id,
        "skill": row.section if row else None,
        "task_type": None,
        "level": None,
    }


# ----------------------------------------------------------------------------- sonuçlar (P08-T05)


def percent_of(c: Completion | None) -> float | None:
    if c is None:
        return None
    if c.ki_score is not None:
        return round(c.ki_score / 5 * 100, 1)
    if c.raw_score is not None and c.max_score:
        return round(c.raw_score / c.max_score * 100, 1)
    return None


def hardest_items(db: Session, a: Assignment, limit: int = 3) -> list[dict]:
    """Ödeve bağlı denemelerde doğru oranı en düşük, otomatik puanlanan item'lar."""
    rows = db.execute(
        select(Attempt.task_id, ItemResponse.item_id, ItemResponse.is_correct)
        .join(ItemResponse, ItemResponse.attempt_id == Attempt.id)
        .where(
            Attempt.assignment_id == a.id,
            Attempt.status == "submitted",
            ItemResponse.needs_review.is_(False),
            ItemResponse.max_points > 0,
        )
    ).all()
    stats: dict[tuple[str, str], list[int]] = {}
    for task_id, item_id, ok in rows:
        s = stats.setdefault((task_id, item_id), [0, 0])
        s[0] += int(ok)
        s[1] += 1
    prompts: dict[tuple[str, str], str] = {}
    for task_id in {t for t, _ in stats}:
        row = db.get(TaskRow, task_id)
        for item in (row.content.get("items") if row else None) or []:
            prompts[(task_id, item.get("id"))] = anzeige.frage(item)
    out = [
        {
            "task_id": t,
            "item_id": i,
            "prompt": prompts.get((t, i)) or i,
            "correct": c,
            "total": n,
            "rate": round(c / n * 100, 1),
        }
        for (t, i), (c, n) in stats.items()
    ]
    out.sort(key=lambda x: (x["rate"], -x["total"]))
    return [x for x in out if x["rate"] < 100][:limit]
