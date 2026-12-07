"""İçeriği veritabanına yükler (P02-T03).

Kullanım:
    docker compose exec api python -m app.content.seed
    docker compose exec api python -m app.content.seed --include-examples --include-drafts

- `id` üzerinden upsert eder. İçerik değişmediyse (aynı content_hash) dokunmaz.
- `CONTENT_INCLUDE_DRAFTS=false` iken `format_reviewed` altındaki görevler yüklenmez.
  `_examples` görevleri bu filtreden muaftır ama yalnızca `--include-examples`
  (veya CONTENT_INCLUDE_EXAMPLES=true) ile yüklenir.
- content/ klasöründen silinen görevler veritabanından silinmez (eski denemeler onlara
  bağlı), yalnızca `active=false` yapılır ve katalogda görünmez.
- Hatalı dosyalar atlanır ve listelenir. `--strict` ile hata varsa hiçbir şey yüklenmez.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import update
from sqlalchemy.orm import Session

from app.content.loader import ContentBundle, load_content
from app.content.models import ExamSetRow, StrategyCardRow, TaskRow
from app.content.schema import REVIEW_ORDER, ReviewStatus, Task
from app.core.config import get_settings
from app.core.db import SessionLocal


@dataclass
class SeedStats:
    created: int = 0
    updated: int = 0
    unchanged: int = 0
    deactivated: int = 0
    skipped_drafts: int = 0

    def __str__(self) -> str:
        return (
            f"{self.created} yeni, {self.updated} güncellendi, {self.unchanged} değişmedi, "
            f"{self.deactivated} pasif yapıldı, {self.skipped_drafts} taslak atlandı"
        )


def content_hash(data: dict) -> str:
    raw = json.dumps(data, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _is_publishable(task: Task, include_drafts: bool) -> bool:
    if include_drafts:
        return True
    return REVIEW_ORDER.index(task.meta.review_status) >= REVIEW_ORDER.index(
        ReviewStatus.FORMAT_REVIEWED
    )


def _upsert(db: Session, model, key: str, values: dict, stats: SeedStats) -> None:
    row = db.get(model, key)
    if row is None:
        db.add(model(id=key, active=True, **values))
        stats.created += 1
    elif row.content_hash == values["content_hash"] and row.active:
        stats.unchanged += 1
    else:
        for k, v in values.items():
            setattr(row, k, v)
        row.active = True
        stats.updated += 1


def _deactivate_missing(db: Session, model, keep: set[str], stats: SeedStats) -> None:
    result = db.execute(
        update(model)
        .where(model.active.is_(True), model.id.not_in(keep or {""}))
        .values(active=False)
    )
    stats.deactivated += result.rowcount or 0


def seed_bundle(
    db: Session, bundle: ContentBundle, include_drafts: bool, include_examples: bool
) -> SeedStats:
    stats = SeedStats()

    task_ids: set[str] = set()
    for task in bundle.tasks.values():
        is_example = task.id in bundle.examples
        if is_example and not include_examples:
            continue
        if not is_example and not _is_publishable(task, include_drafts):
            stats.skipped_drafts += 1
            continue
        data = task.model_dump(mode="json")
        _upsert(
            db,
            TaskRow,
            task.id,
            {
                "task_type": task.task_type,
                "exam_format": task.exam_format.value if task.exam_format else None,
                "skill": task.skill.value,
                "level": task.level.value,
                "topics": task.topics,
                "title": task.title,
                "content": data,
                "review_status": task.meta.review_status.value,
                "is_example": is_example,
                "content_hash": content_hash(data),
            },
            stats,
        )
        task_ids.add(task.id)
    db.flush()  # sınav setleri yalnızca yüklenen görevlere başvurabilsin
    _deactivate_missing(db, TaskRow, task_ids, stats)

    set_ids: set[str] = set()
    for es in bundle.exam_sets.values():
        if not set(es.tasks) <= task_ids:
            continue  # görevlerinden biri yüklenmediyse (taslak) set de yüklenmez
        data = es.model_dump(mode="json")
        _upsert(
            db,
            ExamSetRow,
            es.id,
            {
                "kind": es.kind,
                "section": es.section.value if es.section else None,
                "exam_format": es.exam_format.value,
                "title": es.title,
                "task_ids": es.tasks,
                "rules": data["rules"],
                "content": data,
                "content_hash": content_hash(data),
            },
            stats,
        )
        set_ids.add(es.id)
    _deactivate_missing(db, ExamSetRow, set_ids, stats)

    card_ids: set[str] = set()
    for card in bundle.strategies.values():
        data = card.model_dump(mode="json")
        _upsert(
            db,
            StrategyCardRow,
            card.id,
            {"content": data, "content_hash": content_hash(data)},
            stats,
        )
        card_ids.add(card.id)
    _deactivate_missing(db, StrategyCardRow, card_ids, stats)

    db.commit()
    return stats


def run(
    content_dir: str | None = None,
    include_examples: bool | None = None,
    include_drafts: bool | None = None,
    strict: bool = False,
) -> int:
    settings = get_settings()
    root = Path(content_dir or settings.content_dir)
    examples = settings.content_include_examples if include_examples is None else include_examples
    drafts = settings.content_include_drafts if include_drafts is None else include_drafts

    bundle = load_content(root, include_examples=examples)
    for issue in bundle.errors:
        print(issue)
    if bundle.errors and strict:
        print(f"{len(bundle.errors)} hata var, --strict nedeniyle hiçbir şey yüklenmedi.")
        return 1

    with SessionLocal() as db:
        stats = seed_bundle(db, bundle, include_drafts=drafts, include_examples=examples)
    print(f"Seed tamam: {stats}")
    if bundle.errors:
        print(
            f"Uyarı: {len(bundle.errors)} hatalı dosya atlandı. Ayrıntı: python -m app.content.validate"
        )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Fluencify içerik seed")
    parser.add_argument("content_dir", nargs="?", default=None)
    parser.add_argument("--include-examples", action="store_true", default=None)
    parser.add_argument("--include-drafts", action="store_true", default=None)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args(argv)
    return run(args.content_dir, args.include_examples, args.include_drafts, args.strict)


if __name__ == "__main__":
    sys.exit(main())
