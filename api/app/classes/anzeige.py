"""Öğretmen sonuç ekranı için okunur metin (P08-T05 düzeltmesi).

Cevap ve çözüm değerleri ham haliyle kimliklerden oluşur (`"b"`, `{"g1": "a"}`,
`["idee", "ablauf"]`). Burada görev içeriğindeki metinlere çevrilir:
- single_choice: seçenek metni
- gap_select: "(1) weil · (2) Bevor" (boşluk başına seçenek metni)
- match / category: "sol → sağ" çiftleri
- order: "1. … · 2. …", text_select: seçilen kelimeler
- short_answer / serbest metin: olduğu gibi
Soru metnindeki `{{g1}}` yer tutucuları "___" olur.
"""

from __future__ import annotations

import re
from typing import Any

GAP = re.compile(r"\{\{\s*[\w-]+\s*\}\}")
LISTS = ("options", "parts", "segments", "statements", "targets", "categories")


def kurz(text: Any, n: int = 80) -> str:
    s = " ".join(str(text or "").split())
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def frage(item: dict, n: int = 160) -> str:
    """Sorunun kısa metni: önce prompt, yoksa metin (boşluklar ___)."""
    text = item.get("prompt") or item.get("stem") or item.get("text") or item.get("id") or ""
    return kurz(GAP.sub("___", str(text)), n)


def _labels(item: dict) -> dict[str, str]:
    out: dict[str, str] = {}
    for key in LISTS:
        for entry in item.get(key) or []:
            if isinstance(entry, dict) and entry.get("id") is not None:
                out[str(entry["id"])] = str(entry.get("text") or entry.get("label") or entry["id"])
    return out


def _gap_labels(item: dict) -> list[tuple[str, dict[str, str]]]:
    gaps = []
    for gap in item.get("gaps") or []:
        if isinstance(gap, dict):
            opts = {
                str(o.get("id")): str(o.get("text") or o.get("id"))
                for o in gap.get("options") or []
            }
            gaps.append((str(gap.get("id")), opts))
    return gaps


def wert(item: dict, value: Any) -> str | None:
    """Cevap veya çözüm değerinin okunur hali; boşsa None."""
    if value is None or value == "" or value == [] or value == {}:
        return None
    labels = _labels(item)
    kind = item.get("type")

    if kind == "gap_select" and isinstance(value, dict):
        parts = []
        for i, (gid, opts) in enumerate(_gap_labels(item), start=1):
            if gid in value:
                v = value.get(gid)
                parts.append(
                    f"({i}) {kurz(opts.get(str(v), v), 40) if v not in (None, '') else '–'}"
                )
        return " · ".join(parts) or None

    if isinstance(value, dict):
        pairs = [
            f"{kurz(labels.get(str(k), k), 40)} → {kurz(labels.get(str(v), v), 30) if v not in (None, '') else '–'}"
            for k, v in value.items()
        ]
        return " · ".join(pairs) or None

    if isinstance(value, list):
        texts = [labels.get(str(v), str(v)) for v in value]
        if kind == "order":
            return " · ".join(f"{i}. {kurz(t, 35)}" for i, t in enumerate(texts, start=1))
        return ", ".join(kurz(t, 40) for t in texts)

    if isinstance(value, bool):
        return "richtig" if value else "falsch"

    return kurz(labels.get(str(value), value), 120)
