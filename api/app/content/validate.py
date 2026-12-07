"""İçerik doğrulama aracı (P02-T02).

Kullanım:
    docker compose exec api python -m app.content.validate          # /content
    python tools/validate_content.py                                # repo kökünden

Hata varsa çıkış kodu 1 olur (CI kırılır). Uyarılar CI'ı kırmaz.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from app.content.loader import load_content
from app.core.config import get_settings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Fluencify içerik doğrulama")
    parser.add_argument("content_dir", nargs="?", default=None, help="varsayılan: CONTENT_DIR")
    args = parser.parse_args(argv)

    root = Path(args.content_dir or get_settings().content_dir).resolve()
    bundle = load_content(root, include_examples=True)

    for issue in sorted(bundle.issues, key=lambda i: (i.file, i.line or 0)):
        print(issue)

    print(
        f"\n{len(bundle.tasks)} görev, {len(bundle.exam_sets)} sınav seti, "
        f"{len(bundle.strategies)} strateji kartı · "
        f"{len(bundle.errors)} hata, {len(bundle.warnings)} uyarı"
    )
    return 1 if bundle.errors else 0


if __name__ == "__main__":
    sys.exit(main())
