"""Quiz soruları soru bankasından gelir (P12-T01); yeni içerik formatı yok.

Kaynaklar: `single_choice` item'ları (soru + seçenekler) ve `gap_select` item'larının her boşluğu
(boşluğun geçtiği cümle, boşluk "____", diğer boşluklar doğru cevaplarıyla doldurulur).
Soru anahtarı: "task_id:item_id" veya "task_id:item_id:gap_id".
"""

from __future__ import annotations

import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.content.models import TaskRow

GAP = "____"
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


def _gap_prompt(text: str, gap_id: str, answers: dict[str, str]) -> str:
    def fill(m: re.Match) -> str:
        gid = m.group(1)
        return GAP if gid == gap_id else answers.get(gid, "…")

    filled = re.sub(r"\{\{\s*([\w-]+)\s*\}\}", fill, text)
    for sentence in _SENTENCE_END.split(filled):
        if GAP in sentence:
            return " ".join(sentence.split())
    return " ".join(filled.split())


def questions_of_task(row: TaskRow) -> list[dict]:
    out: list[dict] = []
    for item in row.content.get("items") or []:
        kind = item.get("type")
        if kind == "single_choice":
            out.append(
                {
                    "key": f"{row.id}:{item['id']}",
                    "task_id": row.id,
                    "item_id": item["id"],
                    "gap_id": None,
                    "prompt": item.get("prompt") or "",
                    "options": [
                        {"id": o["id"], "text": o["text"]} for o in item.get("options", [])
                    ],
                    "answer": item.get("answer"),
                }
            )
        elif kind == "gap_select":
            gaps = item.get("gaps") or []
            answer = item.get("answer") or {}
            texts = {
                g["id"]: next(
                    (o["text"] for o in g.get("options", []) if o["id"] == answer.get(g["id"])), "…"
                )
                for g in gaps
            }
            for g in gaps:
                out.append(
                    {
                        "key": f"{row.id}:{item['id']}:{g['id']}",
                        "task_id": row.id,
                        "item_id": item["id"],
                        "gap_id": g["id"],
                        "prompt": _gap_prompt(item.get("text") or "", g["id"], texts),
                        "options": [
                            {"id": o["id"], "text": o["text"]} for o in g.get("options", [])
                        ],
                        "answer": answer.get(g["id"]),
                    }
                )
    return [q for q in out if q["prompt"] and len(q["options"]) >= 2 and q["answer"]]


def candidate_questions(
    db: Session, *, skill: str | None = None, level: str | None = None
) -> list[tuple[TaskRow, dict]]:
    q = select(TaskRow).where(TaskRow.active).order_by(TaskRow.skill, TaskRow.level, TaskRow.id)
    if skill:
        q = q.where(TaskRow.skill == skill)
    if level:
        q = q.where(TaskRow.level == level)
    return [(row, question) for row in db.scalars(q) for question in questions_of_task(row)]


def resolve(db: Session, keys: list[str]) -> list[dict]:
    """Anahtarlardan soru kopyaları (sıra korunur). Bilinmeyen anahtar → KeyError."""
    out = []
    cache: dict[str, dict[str, dict]] = {}
    for key in keys:
        task_id = key.split(":", 1)[0]
        if task_id not in cache:
            row = db.get(TaskRow, task_id)
            cache[task_id] = (
                {q["key"]: q for q in questions_of_task(row)} if row and row.active else {}
            )
        if key not in cache[task_id]:
            raise KeyError(key)
        out.append(cache[task_id][key])
    return out
