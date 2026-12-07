"""İçeriği veritabanına yükler (repo kökünden çalıştırmak için kısayol).

    python tools/seed_content.py --include-examples

Docker ile: `docker compose exec api python -m app.content.seed`
Asıl kod: api/app/content/seed.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "api"))

from app.content.seed import main  # noqa: E402

if __name__ == "__main__":
    args = sys.argv[1:]
    if not any(not a.startswith("-") for a in args):
        args = [str(ROOT / "content"), *args]
    sys.exit(main(args))
