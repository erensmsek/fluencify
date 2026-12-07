"""Seed (P02-T03): idempotent, güncelleme, silinen görev pasifleşir, taslak filtresi."""

from pathlib import Path

from sqlalchemy import select

from app.content.loader import load_content
from app.content.models import TaskRow
from app.content.schema import ReviewStatus
from app.content.seed import seed_bundle
from tests.conftest import CONTENT_ROOT


def _bundle():
    return load_content(Path(CONTENT_ROOT), include_examples=True)


def test_seed_is_idempotent(db):
    first = seed_bundle(db, _bundle(), include_drafts=False, include_examples=True)
    assert first.created > 0
    second = seed_bundle(db, _bundle(), include_drafts=False, include_examples=True)
    assert second.created == 0 and second.updated == 0
    assert second.unchanged == first.created


def test_seed_updates_changed_task(db):
    seed_bundle(db, _bundle(), include_drafts=False, include_examples=True)
    bundle = _bundle()
    bundle.tasks["ex-order"] = bundle.tasks["ex-order"].model_copy(update={"title": "Neuer Titel"})
    stats = seed_bundle(db, bundle, include_drafts=False, include_examples=True)
    assert stats.updated == 1
    assert db.get(TaskRow, "ex-order").title == "Neuer Titel"


def test_removed_task_is_deactivated_not_deleted(db):
    seed_bundle(db, _bundle(), include_drafts=False, include_examples=True)
    bundle = _bundle()
    del bundle.tasks["ex-order"]
    stats = seed_bundle(db, bundle, include_drafts=False, include_examples=True)
    assert stats.deactivated == 1
    db.expire_all()
    row = db.get(TaskRow, "ex-order")
    assert row is not None and row.active is False


def test_examples_can_be_excluded(db):
    stats = seed_bundle(db, _bundle(), include_drafts=False, include_examples=False)
    assert stats.created == 0 or not db.scalars(select(TaskRow).where(TaskRow.is_example)).all()


def test_drafts_are_skipped_unless_requested(db):
    bundle = _bundle()
    task = bundle.tasks.pop("ex-order")
    bundle.examples.discard("ex-order")
    draft = task.model_copy(
        update={
            "id": "draft-1",
            "meta": task.meta.model_copy(update={"review_status": ReviewStatus.DRAFT}),
        }
    )
    bundle.tasks["draft-1"] = draft

    stats = seed_bundle(db, bundle, include_drafts=False, include_examples=True)
    assert stats.skipped_drafts == 1
    assert db.get(TaskRow, "draft-1") is None

    seed_bundle(db, bundle, include_drafts=True, include_examples=True)
    assert db.get(TaskRow, "draft-1") is not None
