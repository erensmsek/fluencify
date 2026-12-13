"""İçerik üretim aracı kısayolu (P03-T07). Asıl kod: api/app/content/generate.py

Repo kökünden:
    python3 tools/generate_task.py generate tools/briefs/lesen.yaml [--only les3-0002] [--force]
    python3 tools/generate_task.py check content/testdaf/lesen/LES-3/les3-0002.yaml [--promote]

Komut API imajında çalışır (gateway, LanguageTool ve veritabanı önbelleği orada). API servisi
`content/`'i salt okunur bağladığı için bu kısayol `content/` ve `tools/` klasörlerini
yazılabilir olarak ayrı yollara bağlar ve repo yollarını konteyner yollarına çevirir.
Docker proje adı `COMPOSE_PROJECT_NAME` ile değiştirilebilir.
"""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOUNTS = {"content": "/work/content", "tools": "/tools"}


def to_container(arg: str) -> str:
    path = Path(arg)
    if not path.exists():
        return arg
    rel = path.resolve().relative_to(ROOT)
    top = rel.parts[0]
    if top not in MOUNTS:
        sys.exit(f"{arg}: yalnızca content/ ve tools/ altındaki dosyalar kullanılabilir")
    return "/".join([MOUNTS[top], *rel.parts[1:]])


def main(argv: list[str]) -> int:
    cmd = ["docker", "compose"]
    if os.environ.get("COMPOSE_PROJECT_NAME"):
        cmd += ["-p", os.environ["COMPOSE_PROJECT_NAME"]]
    cmd += ["run", "--rm", "-T", "-e", f"CONTENT_DIR={MOUNTS['content']}"]
    for local, target in MOUNTS.items():
        cmd += ["-v", f"{ROOT / local}:{target}"]
    cmd += ["api", "python", "-m", "app.content.generate", *[to_container(a) for a in argv]]
    return subprocess.call(cmd, cwd=ROOT)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
