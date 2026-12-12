"""Demo için hazır cevaplar (P07-T01): `content/demo/answers.yaml`."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import yaml

from app.core.config import get_settings

ANSWERS_FILE = Path("demo") / "answers.yaml"


@dataclass(frozen=True)
class DemoAnswer:
    task_id: str
    kind: Literal["writing", "speaking"]
    text: str | None = None
    audio: Path | None = None  # içerik klasöründeki dosya
    audio_url: str | None = None  # /media/… (web'in indireceği adres)


def load_answers(content_dir: str | Path | None = None) -> dict[str, DemoAnswer]:
    root = Path(content_dir or get_settings().content_dir)
    path = root / ANSWERS_FILE
    if not path.is_file():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    out: dict[str, DemoAnswer] = {}
    for entry in data.get("answers", []):
        kind = entry["kind"]
        text = audio = url = None
        if kind == "writing":
            # Satır sonları ve sondaki boşluk metnin parçası: önbellek anahtarı birebir aynı olmalı.
            text = (root / "demo" / entry["text_file"]).read_text(encoding="utf-8").strip()
        elif kind == "speaking":
            audio = root / entry["audio"]
            url = "/" + entry["audio"].replace("\\", "/")
        else:
            raise ValueError(f"unbekannte Art: {kind}")
        out[entry["task_id"]] = DemoAnswer(entry["task_id"], kind, text, audio, url)
    return out
