"""Seviye testi API'si (P18-T03).

Akış: POST /api/placement (başlat veya yarım kalanı sürdür) → GET .../next (geçerli bloğun
cevaplanmamış maddeleri) → POST .../answers (blok dolunca durma kuralı sıradaki bloğu açar
veya testi `completed` yapar) → POST .../finish (sonuç). Doğru cevaplar istemciye gitmez;
test sırasında doğru/yanlış bilgisi de dönülmez.
"""

import random
import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.deps import get_current_user
from app.auth.models import User
from app.core.db import get_db
from app.core.errors import AppError
from app.placement.bank import PlacementBank, get_bank, public_item
from app.placement.engine import MAX_BLOCKS, BlockResult, decide
from app.placement.models import PlacementAnswer, PlacementAttempt
from app.placement.schemas import (
    AnswersIn,
    AttemptOut,
    BlockStat,
    NextOut,
    ResultOut,
    SkillStat,
)

router = APIRouter(prefix="/api/placement", tags=["placement"])


# --------------------------------------------------------------------------- yardımcılar


def _new_block(bank: PlacementBank, level: str) -> dict:
    items = bank.items_for(level)
    chosen = random.sample(items, bank.block_size)
    return {"level": level, "item_ids": [i.id for i in chosen]}


def _get_attempt(db: Session, attempt_id: uuid.UUID, user: User) -> PlacementAttempt:
    attempt = db.get(PlacementAttempt, attempt_id)
    if attempt is None or attempt.user_id != user.id:
        raise AppError(404, "PLACEMENT_NOT_FOUND", "Dieser Einstufungstest wurde nicht gefunden.")
    return attempt


def _answers(db: Session, attempt: PlacementAttempt) -> dict[str, PlacementAnswer]:
    rows = db.scalars(select(PlacementAnswer).where(PlacementAnswer.attempt_id == attempt.id))
    return {a.item_id: a for a in rows}


def _block_results(attempt: PlacementAttempt, answers: dict[str, PlacementAnswer]) -> list:
    out = []
    for block in attempt.blocks:
        given = [answers[i] for i in block["item_ids"] if i in answers]
        out.append(
            BlockResult(
                level=block["level"],
                correct=sum(1 for a in given if a.correct),
                total=len(block["item_ids"]),
            )
        )
    return out


def _state(
    attempt: PlacementAttempt, answers: dict[str, PlacementAnswer], bank: PlacementBank
) -> NextOut:
    items = []
    if attempt.status == "in_progress" and attempt.blocks:
        current = attempt.blocks[-1]["item_ids"]
        for item_id in current:
            item = bank.by_id(item_id)
            if item is not None and item_id not in answers:
                items.append(public_item(item))
    return NextOut(
        id=attempt.id,
        status=attempt.status,
        answered=len(answers),
        block_index=max(len(attempt.blocks) - 1, 0),
        max_blocks=MAX_BLOCKS,
        block_size=bank.block_size,
        items=items,
    )


def _result(
    attempt: PlacementAttempt, answers: dict[str, PlacementAnswer], bank: PlacementBank
) -> ResultOut:
    skills: dict[str, list[int]] = {}
    for block in attempt.blocks:
        for item_id in block["item_ids"]:
            item = bank.by_id(item_id)
            if item is None:
                continue
            stat = skills.setdefault(item.skill, [0, 0])
            stat[1] += 1
            if item_id in answers and answers[item_id].correct:
                stat[0] += 1
    return ResultOut(
        id=attempt.id,
        status=attempt.status,
        level=attempt.result_level or "A1",
        ceiling_reached=attempt.ceiling_reached,
        blocks=[
            BlockStat(level=b.level, correct=b.correct, total=b.total)
            for b in _block_results(attempt, answers)
        ],
        skills=[SkillStat(skill=s, correct=c, total=n) for s, (c, n) in skills.items()],
    )


# --------------------------------------------------------------------------- uçlar


@router.post("", response_model=AttemptOut)
def start_placement(
    response: Response,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AttemptOut:
    bank = get_bank()
    attempt = db.scalar(
        select(PlacementAttempt)
        .where(PlacementAttempt.user_id == user.id, PlacementAttempt.status == "in_progress")
        .order_by(PlacementAttempt.started_at.desc())
    )
    if attempt is None:
        attempt = PlacementAttempt(
            user_id=user.id, bank_id=bank.id, blocks=[_new_block(bank, bank.first_level())]
        )
        db.add(attempt)
        db.commit()
        db.refresh(attempt)
        response.status_code = status.HTTP_201_CREATED
    state = _state(attempt, _answers(db, attempt), bank)
    return AttemptOut(**state.model_dump(exclude={"items"}))


@router.get("/{attempt_id}/next", response_model=NextOut)
def next_items(
    attempt_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> NextOut:
    attempt = _get_attempt(db, attempt_id, user)
    return _state(attempt, _answers(db, attempt), get_bank())


@router.post("/{attempt_id}/answers", response_model=NextOut)
def submit_answers(
    attempt_id: uuid.UUID,
    body: AnswersIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> NextOut:
    bank = get_bank()
    attempt = _get_attempt(db, attempt_id, user)
    if attempt.status != "in_progress":
        raise AppError(409, "PLACEMENT_CLOSED", "Dieser Einstufungstest ist bereits beendet.")
    answers = _answers(db, attempt)
    current = attempt.blocks[-1]

    for given in body.answers:
        if given.item_id not in current["item_ids"]:
            raise AppError(409, "ITEM_NOT_IN_BLOCK", "Diese Frage gehört nicht zum aktuellen Teil.")
        if given.item_id in answers:
            raise AppError(409, "ITEM_ANSWERED", "Diese Frage wurde schon beantwortet.")
        item = bank.by_id(given.item_id)
        if item is None or given.option_id not in {o.id for o in item.options}:
            raise AppError(422, "INVALID_OPTION", "Diese Antwortmöglichkeit gibt es nicht.")
        row = PlacementAnswer(
            attempt_id=attempt.id,
            item_id=item.id,
            level=item.level,
            option_id=given.option_id,
            correct=given.option_id == item.answer,
        )
        db.add(row)
        answers[item.id] = row

    if all(i in answers for i in current["item_ids"]):
        decision = decide(_block_results(attempt, answers), bank.levels())
        if decision.next_level is not None:
            attempt.blocks = [*attempt.blocks, _new_block(bank, decision.next_level)]
        else:
            attempt.status = "completed"
            attempt.result_level = decision.result_level
            attempt.ceiling_reached = decision.ceiling_reached

    db.commit()
    db.refresh(attempt)
    return _state(attempt, answers, bank)


@router.post("/{attempt_id}/finish", response_model=ResultOut)
def finish_placement(
    attempt_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ResultOut:
    attempt = _get_attempt(db, attempt_id, user)
    if attempt.status == "in_progress":
        raise AppError(409, "PLACEMENT_NOT_COMPLETE", "Bitte beantworten Sie zuerst alle Fragen.")
    if attempt.status == "completed":
        attempt.status = "finished"
        attempt.finished_at = datetime.now(UTC)
        # P18-T05: sonuç kullanıcının seviyesi olur (elle seçilen seviyenin de üstüne yazar).
        if attempt.result_level:
            user.level = attempt.result_level
            user.level_source = "placement"
        db.commit()
        db.refresh(attempt)
    return _result(attempt, _answers(db, attempt), get_bank())
