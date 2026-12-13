"""KI-Bewertung kalibrasyonu kısayolu (P04-T02). Asıl kod: api/app/ai/calibration.py

Repo kökünden (Docker yığını çalışırken):

    python tools/eval_feedback.py [--models groq,groq_alt,cloudflare] [--repeats 3] [--only kal-01,kal-07]

Set: content/calibration/kal-*.yaml. Rapor Markdown tablosu olarak yazdırılır.
"""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main(argv: list[str]) -> int:
    cmd = ["docker", "compose"]
    if os.environ.get("COMPOSE_PROJECT_NAME"):
        cmd += ["-p", os.environ["COMPOSE_PROJECT_NAME"]]
    cmd += ["exec", "-T", "api", "python", "-m", "app.ai.calibration", *argv]
    return subprocess.call(cmd, cwd=ROOT)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
