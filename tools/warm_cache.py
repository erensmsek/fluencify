"""Demo önbelleğini ısıtma kısayolu (P07-T01). Asıl kod: api/app/demo/warm_cache.py

Docker ile (önerilen):
    docker compose exec api python -m app.demo.warm_cache
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "api"))

from app.demo.warm_cache import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
