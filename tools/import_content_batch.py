"""İçerik ekibinin teslim dosyalarını content/ altına dağıtır (bkz. docs/icerik-ekibi-rehberi.md).

Ekip, yapay zekâ ile ürettiği YAML'ları tek bir .md / .txt / .yaml dosyasında toplar:
```yaml ... ``` kod blokları veya `---` ile ayrılmış YAML belgeleri. Bu araç her belgeyi türüne
göre doğru klasöre yazar:

    görev (task_type var)       → content/uebungen/<skill>/<task_type>/<id>.yaml  (GEN-…)
                                  content/testdaf/<skill>/<task_type>/<id>.yaml   (LES-, HOE- …)
    strateji kartı (schritte)   → content/strategies/<id>.yaml
    kelime destesi (cards)      → content/decks/<id>.yaml
    seviye testi (questions)    → content/einstufung/<id>.yaml
    sesi olmayan Hören görevi   → content-inbox/hoeren/<id>.yaml  (P03-T05 ile ses üretilince taşınır)

Kullanım (repo kökünden):
    python tools/import_content_batch.py teslim/mert-1.md teslim/kayra-1.md
    python tools/validate_content.py
Var olan dosyanın üzerine yalnızca --overwrite ile yazılır.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
FENCE = re.compile(r"```(?:ya?ml)?[ \t]*\n(.*?)```", re.S)
GENERIC = re.compile(r"^GEN-")


def documents(text: str) -> list[dict]:
    blocks = FENCE.findall(text) or [text]
    docs = []
    for block in blocks:
        for doc in yaml.safe_load_all(block):
            if isinstance(doc, dict):
                docs.append(doc)
    return docs


def target(doc: dict, content: Path) -> tuple[Path | None, str]:
    doc_id = str(doc.get("id") or "").strip()
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", doc_id):
        return None, f"geçersiz veya eksik id: {doc_id!r}"
    if "task_type" in doc:
        ttype = str(doc["task_type"])
        skill = str(doc.get("skill") or "diger")
        audio = [s for s in doc.get("stimulus") or [] if s.get("kind") == "audio"]
        if any(not (content / "media" / str(s.get("src", ""))).is_file() for s in audio):
            return content.parent / "content-inbox" / "hoeren" / f"{doc_id}.yaml", "ses bekliyor"
        base = "uebungen" if GENERIC.match(ttype) else "testdaf"
        return content / base / skill / ttype / f"{doc_id}.yaml", "görev"
    if "schritte" in doc:
        return content / "strategies" / f"{doc_id}.yaml", "strateji"
    if "cards" in doc:
        return content / "decks" / f"{doc_id}.yaml", "deste"
    if "questions" in doc:
        return content / "einstufung" / f"{doc_id}.yaml", "seviye testi"
    return None, "türü anlaşılamadı (task_type / schritte / cards / questions yok)"


def run(paths: list[Path], content: Path, overwrite: bool = False) -> int:
    errors = 0
    for path in paths:
        try:
            docs = documents(path.read_text(encoding="utf-8-sig"))
        except yaml.YAMLError as exc:
            print(f"HATA  {path.name}: YAML okunamadı: {exc}".splitlines()[0])
            errors += 1
            continue
        for doc in docs:
            dest, kind = target(doc, content)
            if dest is None:
                print(f"HATA  {path.name}: {kind}")
                errors += 1
                continue
            if dest.exists() and not overwrite:
                print(
                    f"ATLA  {path.name}: {dest.relative_to(content.parent)} zaten var (--overwrite)"
                )
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(
                yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=100),
                encoding="utf-8",
            )
            print(f"yaz   {dest.relative_to(content.parent)}  ({kind})")
    print("\nSonra: python tools/validate_content.py")
    return 1 if errors else 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="İçerik ekibi teslimlerini content/ altına dağıtır"
    )
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--content", type=Path, default=ROOT / "content")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    return run(args.files, args.content, args.overwrite)


if __name__ == "__main__":
    sys.exit(main())
