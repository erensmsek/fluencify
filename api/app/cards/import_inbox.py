"""İçerik ekibinin kart listelerini (Markdown) deste YAML'ına çevirir (P11-T01, P21).

Girdi biçimi (content-inbox/mert/Mert – Kelime kartları – <Seviye> <Konu>.md):

    Deste: Wohnen · A1
    Konu: ev (wohnen)
    ## Bölüm başlığı
    1. Wohnung | die | die Wohnungen | Nomen | Tanım | Örnek cümle | Türkçesi
    💡 Püf noktası: ...

Kullanım (repo kökünden):
    python api/app/cards/import_inbox.py content-inbox/mert content/decks

Çıktı her çalıştırmada aynıdır; elle düzeltme YAML'da değil Markdown'da yapılır, sonra tekrar
çalıştırılır. Çıkan dosyalar `python -m app.cards.seed --check` ile doğrulanır.
"""

from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

import yaml

CARD_RE = re.compile(r"^(\d+)\.\s+(.*)$")
DECK_RE = re.compile(r"^Deste:\s*(.+?)\s*·\s*([ABC][12])(?:\s*[–-]\s*([ABC][12]))?\s*$")
TOPIC_RE = re.compile(r"^Konu:.*\(([^)]*)\)")
TIP_PREFIX = "💡 Püf noktası:"
AUTHOR = "Mert Mirzaoğlu"


def slug(text: str) -> str:
    text = text.lower().replace("ß", "ss")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"\bund\b", " ", text)
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def parse(path: Path) -> dict:
    title = level = level_to = None
    topics: list[str] = []
    sections: list[dict] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        if m := DECK_RE.match(line):
            title, level, level_to = m.group(1), m.group(2), m.group(3)
        elif m := TOPIC_RE.match(line):
            topics = [t.strip() for t in m.group(1).split(",") if t.strip()]
        elif line.startswith("## "):
            sections.append({"title": line[3:].strip(), "tip_tr": None, "cards": []})
        elif line.startswith(TIP_PREFIX) and sections:
            sections[-1]["tip_tr"] = line[len(TIP_PREFIX) :].strip()
        elif (m := CARD_RE.match(line)) and sections:
            parts = [p.strip() for p in m.group(2).split("|")]
            if len(parts) != 7:
                raise ValueError(
                    f"{path.name}: Karte {m.group(1)} hat {len(parts)} statt 7 Spalten"
                )
            word, article, plural, pos, definition, example, tr = parts
            sections[-1]["cards"].append(
                {
                    "n": int(m.group(1)),
                    "word": word,
                    "article": None if article in {"", "-", "–"} else article,
                    "plural": None if plural in {"", "-", "–"} else plural,
                    "pos": pos,
                    "definition": definition,
                    "example": example or None,
                    "translation_tr": tr or None,
                }
            )
    if not (title and level and sections):
        raise ValueError(f"{path.name}: 'Deste:'-Zeile oder Abschnitte fehlen")
    deck_id = slug(f"{level}{level_to or ''} {title}")
    deck: dict = {"id": deck_id, "title": title}
    deck["description"] = None
    deck["level"] = level
    if level_to:
        deck["level_to"] = level_to
    deck["topics"] = topics
    deck["meta"] = {
        "author": AUTHOR,
        "review_status": "format_reviewed",
        "source": f"content-inbox/{path.parent.name}/{path.name}",
    }
    deck["sections"] = sections
    return deck


def main(argv: list[str]) -> int:
    src, dst = Path(argv[0]), Path(argv[1])
    dst.mkdir(parents=True, exist_ok=True)
    files = sorted(src.glob("*Kelime kartları*.md"))
    decks = [parse(f) for f in files]
    order = {"A1": 0, "A2": 1, "B1": 2, "B2": 3, "C1": 4}
    decks.sort(key=lambda d: (order[d["level"]], d.get("level_to") or "", d["title"]))
    for pos, deck in enumerate(decks, start=1):
        deck["position"] = pos * 10
        # position, meta'dan önce dursun (okunabilirlik)
        ordered = {k: deck[k] for k in deck if k not in {"position", "meta", "sections"}}
        ordered |= {
            "position": deck["position"],
            "meta": deck["meta"],
            "sections": deck["sections"],
        }
        if ordered.get("description") is None:
            ordered.pop("description")
        out = dst / f"{deck['id']}.yaml"
        header = f"# Automatisch erzeugt aus {deck['meta']['source']} (app/cards/import_inbox.py)\n"
        out.write_text(
            header + yaml.safe_dump(ordered, allow_unicode=True, sort_keys=False, width=100),
            encoding="utf-8",
        )
        n = sum(len(s["cards"]) for s in deck["sections"])
        print(f"{out}: {n} Karten")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
