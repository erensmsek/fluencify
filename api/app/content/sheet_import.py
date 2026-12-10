"""Google Sheets içerik tablosu → YAML (içerik ekibi için, bkz. docs/icerik-ekibi-rehberi.md).

Kod bilmeyen ekip üyeleri alıştırmaları paylaşılan bir Google Sheets dosyasına yazar. Her sekme
bir alıştırma biçimidir (çoktan seçmeli, boşluk doldurma …). Bu modül sekmeleri CSV olarak okur,
satırları görev sözlüklerine çevirir, şemaya ve görev tipi kurallarına göre denetler ve geçerli
olanları `content/` altına YAML olarak yazar.

Kurallar (tabloda da yazılı):
- Aynı "Görev ID"yi taşıyan satırlar tek bir görevdir. Görev bilgileri (tip, seviye, konu,
  başlık, talimat, metin, süre, durum) **ilk satıra** yazılır; sonraki satırlarda boş kalabilir.
- "Durum" = taslak | kontrol edildi | format onaylı | onaylandı. "taslak" satırlar aktarılmaz.
- Hören görevlerinin sesi henüz yoksa görev yazılmaz, yalnızca senaryosu
  `media/_sources/hoeren/<id>.yaml` olarak kaydedilir (ses: Piper, P03-T05).

Komut satırı: `python tools/sheet_to_yaml.py` (bkz. o dosya).
"""

from __future__ import annotations

import csv
import datetime as dt
import io
import re
import unicodedata
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from app.content.schema import TOPICS, StrategyCard, Task
from app.content.task_type_rules import ALL_RULES, GENERIC, check_task_rules

# --------------------------------------------------------------------------- tablo tanımı

STATUS = {
    "taslak": None,  # aktarılmaz
    "kontrol edildi": "auto_checked",
    "format onaylı": "format_reviewed",
    "onaylandı": "approved",
}
LEVELS = ["A1", "A2", "B1", "B2", "C1"]
SKILLS = {
    "Wortschatz": "wortschatz",
    "Grammatik": "grammatik",
    "Lesen": "lesen",
    "Hören": "hoeren",
    "Schreiben": "schreiben",
    "Sprechen": "sprechen",
}
HOEREN_TYPES = {"GEN-LISTEN", "GEN-DICTATION", "HOE-1", "HOE-4", "HOE-6", "HOE-7"}

TASK_COLS = [
    "Görev ID",
    "Görev tipi",
    "Beceri",
    "Seviye",
    "Konu",
    "Başlık",
    "Talimat",
    "Metin",
    "Süre (dk)",
]
END_COLS = ["Açıklama", "Hazırlayan", "Durum", "Kontrol eden", "Not"]
META_COLS = ["Hazırlayan", "Durum", "Kontrol eden", "Not"]


@dataclass(frozen=True)
class Tab:
    key: str
    title: str
    columns: list[str]
    task_types: list[str] = field(default_factory=list)
    instructions: str = ""  # Talimat boşsa kullanılan Almanca varsayılan


TABS: list[Tab] = [
    Tab(
        "single_choice",
        "Çoktan seçmeli",
        TASK_COLS + ["Soru", "A", "B", "C", "D", "Doğru"] + END_COLS,
        ["GEN-MC", "GEN-READ", "GEN-LISTEN", "LES-3", "HOE-6"],
        "Wählen Sie die richtige Antwort.",
    ),
    Tab(
        "gap_select",
        "Boşluk doldurma",
        TASK_COLS + ["Boşluk no", "A", "B", "C", "D", "Doğru"] + END_COLS,
        ["GEN-GAP", "LES-1"],
        "Wählen Sie für jede Lücke das passende Wort.",
    ),
    Tab(
        "match",
        "Eşleştirme",
        TASK_COLS + ["Sol taraf", "Doğru eşi"] + END_COLS,
        ["GEN-MATCH", "LES-4", "LES-6"],
        "Ordnen Sie zu. Nicht alle Antworten passen.",
    ),
    Tab(
        "category",
        "Tablo",
        TASK_COLS + ["Kategoriler", "İfade", "Doğru kategori"] + END_COLS,
        ["GEN-MATCH", "GEN-READ", "GEN-LISTEN", "LES-5", "HOE-4"],
        "Ordnen Sie jede Aussage der richtigen Kategorie zu.",
    ),
    Tab(
        "order",
        "Sıralama",
        TASK_COLS + ["Soru no", "Parça (doğru sırayla)"] + END_COLS,
        ["GEN-ORDER", "LES-2"],
        "Bringen Sie die Teile in die richtige Reihenfolge.",
    ),
    Tab(
        "text_select",
        "Metinde işaretleme",
        TASK_COLS + ["Parça", "İşaretlenmeli mi?"] + END_COLS,
        ["GEN-READ", "GEN-LISTEN", "LES-7", "HOE-7"],
        "Klicken Sie auf die passenden Stellen.",
    ),
    Tab(
        "short_answer",
        "Kısa cevap",
        TASK_COLS + ["Soru", "Kabul edilen cevaplar"] + END_COLS,
        ["GEN-READ", "GEN-LISTEN", "GEN-GAP", "GEN-DICTATION", "HOE-1"],
        "Beantworten Sie die Fragen mit wenigen Wörtern.",
    ),
    Tab(
        "open_text",
        "Yazma",
        [
            "Görev ID",
            "Görev tipi",
            "Seviye",
            "Konu",
            "Başlık",
            "Görev metni",
            "Okuma metni",
            "Grafik verisi",
            "En az kelime",
            "En çok kelime",
            "Süre (dk)",
        ]
        + END_COLS,
        ["GEN-WRITE", "SCH-1", "SCH-2"],
    ),
    Tab(
        "speech",
        "Konuşma",
        [
            "Görev ID",
            "Görev tipi",
            "Seviye",
            "Konu",
            "Başlık",
            "Görev metni",
            "Okuma metni",
            "Hazırlık (sn)",
            "Konuşma (sn)",
            "Beklenen içerik",
        ]
        + META_COLS,
        ["GEN-SPEAK", "SPR-1", "SPR-2", "SPR-3"],
    ),
    Tab(
        "hoeren_script",
        "Hören senaryo",
        ["Görev ID", "Satır no", "Konuşmacı", "Cinsiyet", "Metin", "Not"],
    ),
    Tab(
        "cards",
        "Kelime kartları",
        [
            "Deste",
            "Wort",
            "Artikel",
            "Plural",
            "Wortart",
            "Definition",
            "Beispielsatz",
            "Seviye",
            "Konu",
            "Türkçe",
        ]
        + META_COLS,
    ),
    Tab(
        "placement",
        "Seviye testi",
        ["Soru ID", "Seviye", "Beceri", "Kısa metin", "Soru", "A", "B", "C", "D", "Doğru"]
        + END_COLS,
    ),
    Tab(
        "strategy",
        "Strateji kartları",
        [
            "Görev tipi",
            "Başlık",
            "Ziel",
            "Schritte",
            "Typische Fehler",
            "Zeitmanagement",
            "Redemittel",
        ]
        + META_COLS,
    ),
    Tab(
        "redemittel",
        "Redemittel",
        ["Kategori", "Redemittel", "Seviye", "Görev tipi"] + META_COLS,
    ),
]
TAB_BY_KEY = {t.key: t for t in TABS}

DEFAULT_SKILL = {
    "GEN-MC": "grammatik",
    "GEN-GAP": "grammatik",
    "GEN-ORDER": "grammatik",
    "GEN-MATCH": "wortschatz",
    "GEN-READ": "lesen",
    "GEN-LISTEN": "hoeren",
    "GEN-DICTATION": "hoeren",
    "GEN-WRITE": "schreiben",
    "GEN-SPEAK": "sprechen",
}

# --------------------------------------------------------------------------- yardımcılar

_TR = str.maketrans("çğıöşüÇĞİÖŞÜäÄß", "cgiosuCGIOSUaAs")


def slug(value: str) -> str:
    s = value.strip().translate(_TR)
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()
    return s


def _split(value: str, sep: str = ";") -> list[str]:
    return [p.strip() for p in value.split(sep) if p.strip()]


def _lines(value: str) -> list[str]:
    out = []
    for line in value.replace(" | ", "\n").splitlines():
        line = re.sub(r"^\s*(?:[-•*]|\d+[.)])\s*", "", line).strip()
        if line:
            out.append(line)
    return out


def _int(value: str) -> int | None:
    value = value.strip().replace(",", ".")
    if not value:
        return None
    return round(float(value))


@dataclass
class Row:
    tab: str
    number: int  # tablodaki satır numarası (başlık = 1)
    cells: dict[str, str]

    def get(self, col: str) -> str:
        return (self.cells.get(col) or "").strip()


@dataclass
class Report:
    written: list[str] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)  # taslak / ses bekliyor
    errors: list[str] = field(default_factory=list)

    def err(self, tab: str, rows: str, msg: str) -> None:
        self.errors.append(f"[{tab}] satır {rows}: {msg}")


def parse_csv(text: str, tab: Tab) -> list[Row]:
    reader = csv.reader(io.StringIO(text))
    header = next(reader, [])
    names = [h.strip() for h in header]
    rows = []
    for n, values in enumerate(reader, start=2):
        cells = {names[i]: v for i, v in enumerate(values) if i < len(names) and names[i]}
        if any(v.strip() for v in cells.values()):
            rows.append(Row(tab.key, n, cells))
    return rows


def _xlsx_rows(data: bytes) -> dict[str, list[Row]]:
    """Excel çalışma kitabını sekme adlarına göre okur (sekme sırası/numarası önemsiz)."""
    from openpyxl import load_workbook  # yalnızca içe aktarmada gerekir

    wb = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    out: dict[str, list[Row]] = {}
    names = {ws.title.strip().casefold(): ws for ws in wb.worksheets}
    for tab in TABS:
        ws = names.get(tab.title.casefold())
        if ws is None:
            continue
        buf = io.StringIO()
        writer = csv.writer(buf)
        for values in ws.iter_rows(values_only=True):
            writer.writerow(["" if v is None else _cell(v) for v in values])
        out[tab.key] = parse_csv(buf.getvalue(), tab)
    return out


def _cell(value: Any) -> str:
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def fetch_sheet(sheet_id: str) -> dict[str, list[Row]]:
    """Bağlantıyı bilen herkesin görüntüleyebildiği Google tablosunu .xlsx olarak indirip okur."""
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=xlsx"
    with urllib.request.urlopen(url, timeout=60) as resp:  # noqa: S310 - sabit Google adresi
        return _xlsx_rows(resp.read())


def read_xlsx(path: Path) -> dict[str, list[Row]]:
    """Elle indirilmiş tablo (Dosya → İndir → Microsoft Excel)."""
    return _xlsx_rows(path.read_bytes())


def read_dir(path: Path) -> dict[str, list[Row]]:
    """Elle indirilmiş CSV'ler: dosya adı sekme anahtarı (`single_choice.csv`) veya sekme adı."""
    out: dict[str, list[Row]] = {}
    for tab in TABS:
        for name in (f"{tab.key}.csv", f"{tab.title}.csv"):
            p = path / name
            if p.is_file():
                out[tab.key] = parse_csv(p.read_text(encoding="utf-8-sig"), tab)
                break
    return out


def _group(rows: list[Row], key_col: str) -> list[tuple[str, list[Row]]]:
    groups: dict[str, list[Row]] = {}
    current = None
    for r in rows:
        key = r.get(key_col) or current
        if not key:
            continue
        current = key
        groups.setdefault(key, []).append(r)
    return list(groups.items())


def _span(rows: list[Row]) -> str:
    return f"{rows[0].number}" if len(rows) == 1 else f"{rows[0].number}–{rows[-1].number}"


# --------------------------------------------------------------------------- görevler


class RowError(ValueError):
    pass


def _options(row: Row) -> list[dict]:
    return [{"id": k.lower(), "text": row.get(k)} for k in "ABCD" if row.get(k)]


def _correct(row: Row) -> str:
    value = row.get("Doğru").upper()[:1]
    if value not in "ABCD" or not row.get(value):
        raise RowError(
            f"satır {row.number}: 'Doğru' A, B, C veya D olmalı ve o seçenek dolu olmalı"
        )
    return value.lower()


def _items(tab: Tab, rows: list[Row]) -> list[dict]:
    first = rows[0]
    if tab.key == "single_choice":
        return [
            {
                "id": f"i{n}",
                "type": "single_choice",
                "prompt": r.get("Soru") or None,
                "options": _options(r),
                "answer": _correct(r),
                "explanation": r.get("Açıklama") or None,
            }
            for n, r in enumerate(rows, start=1)
        ]

    if tab.key == "gap_select":
        items: list[dict] = []
        for r in rows:
            if r.get("Metin") or not items:
                items.append(
                    {
                        "id": f"i{len(items) + 1}",
                        "type": "gap_select",
                        "text": r.get("Metin"),
                        "gaps": [],
                        "answer": {},
                        "_expl": [],
                    }
                )
            item = items[-1]
            no = r.get("Boşluk no") or str(len(item["gaps"]) + 1)
            gid = f"g{_int(no)}"
            item["gaps"].append({"id": gid, "options": _options(r)})
            item["answer"][gid] = _correct(r)
            if r.get("Açıklama"):
                item["_expl"].append(r.get("Açıklama"))
        for item in items:
            item["text"] = re.sub(r"\[(\d+)\]", r"{{g\1}}", item["text"] or "")
            item["explanation"] = " ".join(item.pop("_expl")) or None
            item["prompt"] = None
        return items

    if tab.key == "match":
        targets, answer, rights = [], {}, []
        for r in rows:
            right = r.get("Doğru eşi")
            if right and right not in rights:
                rights.append(right)
        opt_id = {text: f"o{n}" for n, text in enumerate(sorted(rights, key=str.casefold), start=1)}
        for r in rows:
            if r.get("Sol taraf"):
                tid = f"t{len(targets) + 1}"
                targets.append({"id": tid, "text": r.get("Sol taraf")})
                if not r.get("Doğru eşi"):
                    raise RowError(f"satır {r.number}: 'Doğru eşi' boş")
                answer[tid] = opt_id[r.get("Doğru eşi")]
        options = [
            {"id": i, "text": t} for t, i in sorted(opt_id.items(), key=lambda x: int(x[1][1:]))
        ]
        expl = " ".join(r.get("Açıklama") for r in rows if r.get("Açıklama")) or None
        return [
            {
                "id": "i1",
                "type": "match",
                "targets": targets,
                "options": options,
                "answer": answer,
                "explanation": expl,
            }
        ]

    if tab.key == "category":
        cats = _split(first.get("Kategoriler"))
        if len(cats) < 2:
            raise RowError(f"satır {first.number}: 'Kategoriler' en az iki değer (; ile ayrılmış)")
        cat_id = {c: f"k{n}" for n, c in enumerate(cats, start=1)}
        statements, answer = [], {}
        for r in rows:
            sid = f"s{len(statements) + 1}"
            statements.append({"id": sid, "text": r.get("İfade")})
            if r.get("Doğru kategori") not in cat_id:
                raise RowError(f"satır {r.number}: 'Doğru kategori' Kategoriler listesinde yok")
            answer[sid] = cat_id[r.get("Doğru kategori")]
        expl = " ".join(r.get("Açıklama") for r in rows if r.get("Açıklama")) or None
        return [
            {
                "id": "i1",
                "type": "category",
                "categories": [{"id": i, "text": c} for c, i in cat_id.items()],
                "statements": statements,
                "answer": answer,
                "explanation": expl,
            }
        ]

    if tab.key == "order":
        groups: dict[str, list[Row]] = {}
        for r in rows:
            groups.setdefault(r.get("Soru no") or "1", []).append(r)
        items = []
        for n, (_, rs) in enumerate(groups.items(), start=1):
            parts = [
                {"id": f"p{k}", "text": r.get("Parça (doğru sırayla)")}
                for k, r in enumerate(rs, start=1)
            ]
            expl = " ".join(r.get("Açıklama") for r in rs if r.get("Açıklama")) or None
            items.append(
                {
                    "id": f"i{n}",
                    "type": "order",
                    "parts": parts,
                    "answer": [p["id"] for p in parts],
                    "explanation": expl,
                }
            )
        return items

    if tab.key == "text_select":
        segments = [{"id": f"z{n}", "text": r.get("Parça")} for n, r in enumerate(rows, start=1)]
        answer = [
            f"z{n}"
            for n, r in enumerate(rows, start=1)
            if r.get("İşaretlenmeli mi?").lower() in ("evet", "e", "ja", "x", "✓")
        ]
        expl = " ".join(r.get("Açıklama") for r in rows if r.get("Açıklama")) or None
        return [
            {
                "id": "i1",
                "type": "text_select",
                "segments": segments,
                "answer": answer,
                "explanation": expl,
            }
        ]

    if tab.key == "short_answer":
        items = []
        for n, r in enumerate(rows, start=1):
            accepted = _split(r.get("Kabul edilen cevaplar"))
            if not accepted:
                raise RowError(f"satır {r.number}: 'Kabul edilen cevaplar' boş")
            longest = max(len(a.split()) for a in accepted)
            items.append(
                {
                    "id": f"i{n}",
                    "type": "short_answer",
                    "prompt": r.get("Soru") or None,
                    "accepted": accepted,
                    "max_words": max(5, longest + 2),
                    "explanation": r.get("Açıklama") or None,
                }
            )
        return items

    raise AssertionError(tab.key)


def _base(tab: Tab, rows: list[Row], task_id: str, task_type: str, status: str) -> dict:
    first = rows[0]
    rule = ALL_RULES[task_type]
    generic = task_type in GENERIC
    skill = SKILLS.get(first.get("Beceri")) if generic and first.get("Beceri") else None
    topics = [t.strip() for t in re.split(r"[;,]", first.get("Konu")) if t.strip()]
    bad = [t for t in topics if t not in TOPICS]
    if bad:
        raise RowError(f"satır {first.number}: bilinmeyen konu {', '.join(bad)}")
    level = first.get("Seviye").upper()
    if level not in LEVELS:
        raise RowError(f"satır {first.number}: 'Seviye' A1, A2, B1, B2 veya C1 olmalı")
    authors = sorted({r.get("Hazırlayan") for r in rows if r.get("Hazırlayan")})
    reviewers = sorted({r.get("Kontrol eden") for r in rows if r.get("Kontrol eden")})
    return {
        "id": task_id,
        "schema_version": 1,
        "task_type": task_type,
        "exam_format": None if generic else rule.exam_format.value,
        "skill": skill or (DEFAULT_SKILL[task_type] if generic else rule.skill.value),
        "level": level,
        "topics": topics,
        "title": first.get("Başlık"),
        "meta": {
            "origin": "ai_draft",
            "authors": authors,
            "review_status": status,
            "reviewed_by": reviewers,
            "license": "internal",
            "created_at": dt.date.today(),
        },
    }


def _task_from_group(
    tab: Tab,
    task_id: str,
    rows: list[Row],
    scripts: dict[str, list[Row]],
    content_dir: Path,
    report: Report,
) -> dict | None:
    first = rows[0]
    status_raw = first.get("Durum").lower()
    if status_raw not in STATUS:
        raise RowError(
            f"satır {first.number}: 'Durum' taslak / kontrol edildi / format onaylı / onaylandı olmalı"
        )
    status = STATUS[status_raw]
    if status is None:
        report.skipped.append(f"[{tab.title}] {task_id}: taslak")
        return None
    task_type = first.get("Görev tipi").upper()
    if task_type not in tab.task_types:
        raise RowError(
            f"satır {first.number}: bu sekmede 'Görev tipi' şunlardan biri olmalı: {', '.join(tab.task_types)}"
        )
    task = _base(tab, rows, task_id, task_type, status)

    if tab.key in ("open_text", "speech"):
        task["instructions"] = first.get("Görev metni")
        stimulus = []
        if first.get("Okuma metni"):
            stimulus.append({"id": "s1", "kind": "text", "body": first.get("Okuma metni")})
        if tab.key == "open_text":
            if first.get("Grafik verisi"):
                data = {}
                for pair in _split(first.get("Grafik verisi")):
                    label, _, value = pair.rpartition(":")
                    data[label.strip()] = (
                        float(value.strip().replace(",", ".")) if value.strip() else None
                    )
                stimulus.append({"id": f"s{len(stimulus) + 1}", "kind": "chart", "data": data})
            minutes = _int(first.get("Süre (dk)"))
            task["timing"] = {"work_seconds": minutes * 60} if minutes else {}
            task["items"] = [
                {
                    "id": "i1",
                    "type": "open_text",
                    "prompt": "Ihr Text:",
                    "min_words": _int(first.get("En az kelime")),
                    "max_words": _int(first.get("En çok kelime")),
                }
            ]
        else:
            task["timing"] = {
                "prep_seconds": _int(first.get("Hazırlık (sn)")),
                "answer_seconds": _int(first.get("Konuşma (sn)")),
            }
            task["items"] = [
                {
                    "id": "i1",
                    "type": "speech",
                    "prompt": "Sprechen Sie jetzt.",
                    "explanation": first.get("Beklenen içerik") or None,
                }
            ]
        task["stimulus"] = stimulus
        task["scoring"] = {"mode": "rubric_ai", "rubric_id": task_type}
        return task

    task["instructions"] = first.get("Talimat") or tab.instructions
    minutes = _int(first.get("Süre (dk)"))
    task["timing"] = {"work_seconds": minutes * 60} if minutes else {}
    task["items"] = _items(tab, rows)
    task["scoring"] = {"mode": "short_answer" if tab.key == "short_answer" else "auto"}

    if task_type in HOEREN_TYPES:
        lines = sorted(scripts.get(task_id, []), key=lambda r: _int(r.get("Satır no")) or 0)
        if not lines:
            raise RowError(
                f"satır {first.number}: Hören görevi için 'Hören senaryo' sekmesinde satır yok"
            )
        transcript = "\n".join(f"{r.get('Konuşmacı')}: {r.get('Metin')}" for r in lines)
        _write_yaml(
            content_dir / "media" / "_sources" / "hoeren" / f"{task_id}.yaml",
            {
                "id": task_id,
                "lines": [
                    {
                        "speaker": r.get("Konuşmacı"),
                        "gender": r.get("Cinsiyet"),
                        "text": r.get("Metin"),
                    }
                    for r in lines
                ],
            },
        )
        audio = f"audio/{task_id}.mp3"
        if not (content_dir / "media" / audio).is_file():
            report.skipped.append(
                f"[{tab.title}] {task_id}: ses dosyası yok (media/{audio}); senaryo kaydedildi"
            )
            return None
        task["stimulus"] = [{"id": "s1", "kind": "audio", "src": audio, "transcript": transcript}]
    elif first.get("Metin") and tab.key != "gap_select":
        task["stimulus"] = [
            {
                "id": "s1",
                "kind": "text",
                "title": first.get("Başlık") or None,
                "body": first.get("Metin"),
            }
        ]
    if (content_dir / "strategies" / f"{task_type}.yaml").is_file():
        task["strategy_id"] = task_type
    return task


def _path_for(content_dir: Path, task: dict) -> Path:
    t = task["task_type"]
    base = "uebungen" if t in GENERIC else "testdaf"
    return content_dir / base / task["skill"] / t / f"{task['id']}.yaml"


def _clean(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {
            k: _clean(v) for k, v in obj.items() if v not in (None, [], {}, "") or k in ("topics",)
        }
    if isinstance(obj, list):
        return [_clean(v) for v in obj]
    return obj


def _write_yaml(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        yaml.safe_dump(_clean(data), allow_unicode=True, sort_keys=False, width=100),
        encoding="utf-8",
    )


# --------------------------------------------------------------------------- dışa aktarma


def export(sheets: dict[str, list[Row]], content_dir: Path) -> Report:
    report = Report()
    scripts: dict[str, list[Row]] = {}
    for tid, rows in _group(sheets.get("hoeren_script", []), "Görev ID"):
        scripts[slug(tid)] = rows

    _export_strategies(sheets.get("strategy", []), content_dir, report)

    for tab in TABS:
        if not tab.task_types:
            continue
        for raw_id, rows in _group(sheets.get(tab.key, []), "Görev ID"):
            task_id = slug(raw_id)
            try:
                task = _task_from_group(tab, task_id, rows, scripts, content_dir, report)
                if task is None:
                    continue
                model = Task.model_validate(_clean(task))
                errors, _warnings = check_task_rules(model)
                if errors:
                    raise RowError("; ".join(errors))
            except (RowError, ValidationError, KeyError, ValueError) as exc:
                msg = exc.errors()[0]["msg"] if isinstance(exc, ValidationError) else str(exc)
                report.err(tab.title, _span(rows), f"{raw_id}: {msg}")
                continue
            path = _path_for(content_dir, task)
            _write_yaml(path, task)
            report.written.append(str(path.relative_to(content_dir)))

    _export_cards(sheets.get("cards", []), content_dir, report)
    _export_placement(sheets.get("placement", []), content_dir, report)
    _export_redemittel(sheets.get("redemittel", []), content_dir, report)
    return report


def _status_ok(row: Row, tab_title: str, label: str, report: Report) -> str | None:
    raw = row.get("Durum").lower()
    if raw not in STATUS:
        report.err(tab_title, str(row.number), f"{label}: 'Durum' geçersiz")
        return None
    return STATUS[raw]


def _export_strategies(rows: list[Row], content_dir: Path, report: Report) -> None:
    for r in rows:
        status = _status_ok(r, "Strateji kartları", r.get("Görev tipi"), report)
        if not status:
            continue
        card = {
            "id": r.get("Görev tipi").upper(),
            "title": r.get("Başlık"),
            "ziel": r.get("Ziel"),
            "schritte": _lines(r.get("Schritte")),
            "typische_fehler": _lines(r.get("Typische Fehler")),
            "zeitmanagement": r.get("Zeitmanagement") or None,
            "redemittel": _lines(r.get("Redemittel")),
        }
        try:
            StrategyCard.model_validate(_clean(card))
        except ValidationError as exc:
            report.err("Strateji kartları", str(r.number), exc.errors()[0]["msg"])
            continue
        path = content_dir / "strategies" / f"{card['id']}.yaml"
        _write_yaml(path, card)
        report.written.append(str(path.relative_to(content_dir)))


def _export_cards(rows: list[Row], content_dir: Path, report: Report) -> None:
    decks: dict[str, list[dict]] = {}
    for r in rows:
        status = _status_ok(r, "Kelime kartları", r.get("Wort"), report)
        if not status:
            continue
        if not (r.get("Deste") and r.get("Wort") and r.get("Definition")):
            report.err("Kelime kartları", str(r.number), "Deste, Wort ve Definition dolu olmalı")
            continue
        decks.setdefault(r.get("Deste"), []).append(
            {
                "wort": r.get("Wort"),
                "artikel": r.get("Artikel") or None,
                "plural": r.get("Plural") or None,
                "wortart": r.get("Wortart") or None,
                "definition": r.get("Definition"),
                "beispiel": r.get("Beispielsatz") or None,
                "niveau": r.get("Seviye").upper() or None,
                "thema": r.get("Konu") or None,
                "tr": r.get("Türkçe") or None,
                "authors": [r.get("Hazırlayan")] if r.get("Hazırlayan") else [],
                "review_status": status,
            }
        )
    for name, cards in decks.items():
        path = content_dir / "decks" / f"{slug(name)}.yaml"
        _write_yaml(path, {"id": slug(name), "title": name, "kind": "wortschatz", "cards": cards})
        report.written.append(str(path.relative_to(content_dir)))


def _export_placement(rows: list[Row], content_dir: Path, report: Report) -> None:
    questions = []
    for r in rows:
        status = _status_ok(r, "Seviye testi", r.get("Soru ID"), report)
        if not status:
            continue
        try:
            answer = _correct(r)
        except RowError as exc:
            report.err("Seviye testi", str(r.number), str(exc))
            continue
        questions.append(
            {
                "id": slug(r.get("Soru ID")) or f"q{r.number}",
                "level": r.get("Seviye").upper(),
                "skill": SKILLS.get(r.get("Beceri"), r.get("Beceri").lower()),
                "text": r.get("Kısa metin") or None,
                "prompt": r.get("Soru"),
                "options": _options(r),
                "answer": answer,
                "explanation": r.get("Açıklama") or None,
                "authors": [r.get("Hazırlayan")] if r.get("Hazırlayan") else [],
                "review_status": status,
            }
        )
    if questions:
        path = content_dir / "einstufung" / "fragen.yaml"
        _write_yaml(path, {"questions": questions})
        report.written.append(str(path.relative_to(content_dir)))


def _export_redemittel(rows: list[Row], content_dir: Path, report: Report) -> None:
    groups: dict[str, list[dict]] = {}
    for r in rows:
        status = _status_ok(r, "Redemittel", r.get("Redemittel"), report)
        if not status or not r.get("Redemittel"):
            continue
        groups.setdefault(r.get("Kategori") or "Allgemein", []).append(
            {
                "text": r.get("Redemittel"),
                "niveau": r.get("Seviye").upper() or None,
                "task_type": r.get("Görev tipi").upper() or None,
                "review_status": status,
            }
        )
    if groups:
        path = content_dir / "decks" / "redemittel.yaml"
        _write_yaml(
            path,
            {
                "id": "redemittel",
                "title": "Redemittel",
                "kind": "redemittel",
                "groups": [{"kategorie": k, "items": v} for k, v in groups.items()],
            },
        )
        report.written.append(str(path.relative_to(content_dir)))
