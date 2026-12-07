"""LLM sağlayıcılarına gerçek bir test isteği atar (repo kökünden çalıştırmak için kısayol).

    python tools/llm_smoke.py
    python tools/llm_smoke.py --list-models

Anahtarlar repo kökündeki .env dosyasından okunur.
Docker ile: `docker compose exec api python -m app.ai.smoke`
Asıl kod: api/app/ai/smoke.py
"""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "api"))
os.chdir(ROOT)  # Settings, .env dosyasını çalışma klasöründe arar
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")  # Windows konsolunda ä/ö/ü

from app.ai.smoke import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
