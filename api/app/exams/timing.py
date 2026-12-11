"""Görev başına sınav süresi (P06-T01).

- Lesen/Schreiben: `timing.work_seconds`.
- Hören: preview + ses süresi × dinleme sayısı + review (+ varsa work_seconds).
- Sprechen: okuma + muhatap sesi + hazırlık + konuşma + yükleme payı.
Ses süresi dosyadan (ffprobe) okunur ve önbelleğe alınır; okunamazsa güvenli bir varsayılan.
"""

from __future__ import annotations

import subprocess
from functools import lru_cache
from pathlib import Path

from app.content.schema import StimulusKind, Task
from app.core.config import get_settings

DEFAULT_TASK_SECONDS = 600
UNKNOWN_AUDIO_SECONDS = 180
SPEAKING_UPLOAD_SECONDS = 30


@lru_cache(maxsize=256)
def _audio_seconds(path: str) -> float | None:
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", path,
    ]  # fmt: skip
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=15, check=True).stdout
        return float(out.strip().splitlines()[0])
    except (OSError, subprocess.SubprocessError, ValueError, IndexError):
        return None


def audio_seconds(src: str) -> float:
    path = Path(get_settings().content_dir) / "media" / src
    seconds = _audio_seconds(str(path)) if path.is_file() else None
    return seconds if seconds is not None else UNKNOWN_AUDIO_SECONDS


def task_seconds(task: Task) -> int:
    t = task.timing
    audio = [s for s in task.stimulus if s.kind == StimulusKind.AUDIO and s.src]
    audio_total = sum(audio_seconds(s.src) for s in audio)  # type: ignore[arg-type]
    if task.skill == "sprechen":
        total = (
            (t.stimulus_visible_seconds or 0)
            + audio_total
            + (t.prep_seconds or 0)
            + (t.answer_seconds or 90)
            + SPEAKING_UPLOAD_SECONDS
        )
        return int(round(total))
    if audio:
        total = (t.preview_seconds or 0) + audio_total * (t.listen_count or 1)
        total += (t.review_seconds or 0) + (t.work_seconds or 0)
        return int(round(total))
    return t.work_seconds or DEFAULT_TASK_SECONDS
