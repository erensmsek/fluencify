"""Desteleri `content/decks/` klasöründen veritabanına yükler (P11-T01).

Kullanım:
    docker compose exec api python -m app.cards.seed
    python -m app.cards.seed --include-drafts

- `id` üzerinden upsert; içerik aynıysa (content_hash) dokunmaz.
- Silinen kartlar/desteler silinmez, `active=false` yapılır (tekrar geçmişi korunur).
- Taslaklar (`review_status: draft`) yalnızca --include-drafts / CONTENT_INCLUDE_DRAFTS ile.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from pydantic import ValidationError
from sqlalchemy import select, update
from sqlalchemy.orm import Session

import app.auth.models  # noqa: F401  (users tablosunu kaydeder; decks.owner_id → users.id)
from app.cards.models import Card, Deck
from app.cards.schema import DeckSpec
from app.content.schema import ReviewStatus
from app.core.config import get_settings
from app.core.db import SessionLocal


@dataclass
class DeckLoad:
    decks: list[DeckSpec] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


def load_decks(decks_dir: Path) -> DeckLoad:
    """`decks_dir/*.yaml` dosyalarını okur ve doğrular; hatalı dosyaları `errors`e yazar."""
    result = DeckLoad()
    if not decks_dir.is_dir():
        return result
    seen: set[str] = set()
    for path in sorted(decks_dir.glob("*.yaml")):
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
            deck = DeckSpec.model_validate(data)
        except (yaml.YAMLError, ValidationError) as exc:
            result.errors.append(f"{path.name}: {exc}")
            continue
        if deck.id in seen:
            result.errors.append(f"{path.name}: doppelte Deck-ID {deck.id}")
            continue
        if path.stem != deck.id:
            result.errors.append(f"{path.name}: Dateiname muss {deck.id}.yaml sein")
            continue
        seen.add(deck.id)
        result.decks.append(deck)
    return result


def _hash(deck: DeckSpec) -> str:
    raw = json.dumps(deck.model_dump(mode="json"), sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def seed_decks(db: Session, decks: list[DeckSpec], *, include_drafts: bool = False) -> dict:
    stats = {"created": 0, "updated": 0, "unchanged": 0, "skipped_drafts": 0, "cards": 0}
    keep: set[str] = set()
    for deck in decks:
        if deck.meta.review_status == ReviewStatus.DRAFT and not include_drafts:
            stats["skipped_drafts"] += 1
            continue
        keep.add(deck.id)
        stats["cards"] += deck.card_count
        digest = _hash(deck)
        row = db.get(Deck, deck.id)
        if row is not None and row.content_hash == digest and row.active:
            stats["unchanged"] += 1
            continue
        stats["updated" if row is not None else "created"] += 1
        if row is None:
            row = Deck(id=deck.id)
            db.add(row)
        row.title = deck.title
        row.description = deck.description
        row.level = deck.level.value
        row.level_to = deck.level_to.value if deck.level_to else None
        row.topics = deck.topics
        row.sections = [{"title": s.title, "tip_tr": s.tip_tr} for s in deck.sections]
        row.owner_id = None
        row.visibility = "public"
        row.position = deck.position
        row.review_status = deck.meta.review_status.value
        row.active = True
        row.content_hash = digest
        db.flush()

        card_ids: set[str] = set()
        for si, section in enumerate(deck.sections):
            for spec in section.cards:
                cid = deck.card_id(spec)
                card_ids.add(cid)
                card = db.get(Card, cid) or Card(id=cid, deck_id=deck.id)
                card.deck_id = deck.id
                card.position = spec.n
                card.section = si
                card.word = spec.word
                card.article = spec.article
                card.plural = spec.plural
                card.pos = spec.pos
                card.definition = spec.definition
                card.example = spec.example
                card.translation_tr = spec.translation_tr
                card.active = True
                db.add(card)
        db.flush()
        stale = select(Card.id).where(Card.deck_id == deck.id, Card.id.not_in(card_ids))
        db.execute(update(Card).where(Card.id.in_(stale)).values(active=False))

    db.execute(
        update(Deck).where(Deck.id.not_in(keep), Deck.owner_id.is_(None)).values(active=False)
    )
    db.commit()
    return stats


def sync_decks(db: Session, *, include_drafts: bool | None = None) -> dict:
    """Ayarlardaki content klasöründen yükler (demo sıfırlama ve testler için kısayol)."""
    settings = get_settings()
    if include_drafts is None:
        include_drafts = settings.content_include_drafts
    loaded = load_decks(Path(settings.content_dir) / "decks")
    stats = seed_decks(db, loaded.decks, include_drafts=include_drafts)
    stats["errors"] = loaded.errors
    return stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Karteikarten-Decks laden (P11-T01)")
    parser.add_argument("decks_dir", nargs="?", help="Standard: <CONTENT_DIR>/decks")
    parser.add_argument("--include-drafts", action="store_true")
    parser.add_argument("--check", action="store_true", help="nur prüfen, nichts schreiben")
    args = parser.parse_args(argv)
    settings = get_settings()
    decks_dir = Path(args.decks_dir) if args.decks_dir else Path(settings.content_dir) / "decks"
    loaded = load_decks(decks_dir)
    for err in loaded.errors:
        print(f"FEHLER {err}")
    cards = sum(d.card_count for d in loaded.decks)
    print(f"{len(loaded.decks)} Decks, {cards} Karten in {decks_dir}")
    if args.check:
        return 1 if loaded.errors else 0
    with SessionLocal() as db:
        stats = seed_decks(
            db, loaded.decks, include_drafts=args.include_drafts or settings.content_include_drafts
        )
    print(f"Decks: {stats}")
    # Hatalı dosya API'nin açılmasını engellemesin (docker compose zinciri); --check ile kesin.
    return 0


if __name__ == "__main__":
    sys.exit(main())
