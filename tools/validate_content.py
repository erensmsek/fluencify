"""İçerik doğrulama (repo kökünden çalıştırmak için kısayol).

    python tools/validate_content.py            # content/ klasörünü kontrol eder
    python tools/validate_content.py content/   # aynı şey

Gereken: `pip install -e api` (veya Docker: `docker compose exec api python -m app.content.validate`).
Asıl kod: api/app/content/validate.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "api"))

from app.content.validate import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or [str(ROOT / "content")]))
