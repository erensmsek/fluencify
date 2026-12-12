"""Demo sıfırlama kısayolu (P07-T02). Asıl kod: api/app/demo/reset.py

Docker ile (önerilen):
    docker compose exec api python -m app.demo.reset --yes
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "api"))

from app.demo.reset import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
