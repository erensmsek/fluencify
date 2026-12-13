"""Konuşma kaydından akıcılık metrikleri (P05-T04, 04 §5 adım 5).

Girdi STT'nin kelime zaman damgalarıdır (Groq Whisper `timestamp_granularities=["word"]` veya
faster-whisper `word_timestamps=True`). Ses dosyası burada gerekmez; metrikler transkript
kaydedilip ses silindikten sonra da yeniden hesaplanabilir.

Telaffuz ölçülmez. Sonuç arayüzde yalnızca "Flüssigkeit (Schätzung)" olarak gösterilir.
Eşikler `speech_metrics.yaml` dosyasındadır.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from functools import lru_cache
from itertools import pairwise
from pathlib import Path
from typing import Any, Literal

import yaml

CONFIG_PATH = Path(__file__).with_name("speech_metrics.yaml")

FluencyBand = Literal["niedrig", "mittel", "hoch"]

_STRIP = re.compile(r"^[\W_]+|[\W_]+$", re.UNICODE)


@dataclass(frozen=True)
class Word:
    """STT'den gelen tek kelime; süreler saniye cinsinden, kaydın başından itibaren."""

    text: str
    start: float
    end: float
    probability: float | None = None


@dataclass(frozen=True)
class SpeechMetrics:
    speaking_seconds: float  # ilk kelimenin başı → son kelimenin sonu
    word_count: int  # dolgular hariç
    words_per_minute: float  # dolgular hariç, konuşma süresine göre
    pause_count: int  # > short_seconds (uzunlar dahil)
    long_pause_count: int  # > long_seconds
    filler_count: int
    speaking_time_ratio: float  # konuşma süresi / verilen süre (0–1)
    mean_word_confidence: float | None  # yalnızca STT olasılık verdiyse
    fluency_band: FluencyBand
    fluency_points: int  # 0–8, bandın dayandığı toplam
    fillers: list[str]  # sayılan dolgular (geri bildirimde örnek göstermek için)

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


@lru_cache
def load_config(path: Path = CONFIG_PATH) -> dict[str, Any]:
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def normalize(token: str) -> str:
    """ "Äh," → "äh"; "Also..." → "also"."""
    return _STRIP.sub("", token.strip()).lower()


def trim_hallucinations(
    words: list[Word], duration: float | None = None, cfg: dict[str, Any] | None = None
) -> list[Word]:
    """Sondaki uydurma kalıp ifadeyi ve ses süresinden sonra başlayan kelimeleri atar."""
    cfg = (cfg or load_config())["hallucinations"]
    kept = [w for w in words if duration is None or w.start < duration]
    for i in range(len(kept) - 1, 0, -1):
        if kept[i].start - kept[i - 1].end >= cfg["min_gap_seconds"]:
            tail = " ".join(t for t in (normalize(w.text) for w in kept[i:]) if t)
            if tail in cfg["phrases"]:
                kept = kept[:i]
            break
    return kept


def _is_hesitation(token: str, cfg: dict[str, Any]) -> bool:
    if token in cfg["always"]:
        return True
    return any(re.fullmatch(p, token) for p in cfg["patterns"])


def filler_flags(words: list[Word], cfg: dict[str, Any] | None = None) -> list[bool]:
    """Her kelime için dolgu mu? Bağlama bağlı dolgular yalnızca duraklama veya başka bir
    dolgu yanındaysa sayılır."""
    fcfg = (cfg or load_config())["fillers"]
    tokens = [normalize(w.text) for w in words]
    hes = [_is_hesitation(t, fcfg) for t in tokens]
    gap = fcfg["context_pause_seconds"]
    contextual = set(fcfg["contextual"])
    flags = list(hes)
    for i, tok in enumerate(tokens):
        if hes[i] or tok not in contextual:
            continue
        pause_before = i == 0 or words[i].start - words[i - 1].end >= gap
        pause_after = i == len(words) - 1 or words[i + 1].start - words[i].end >= gap
        # Başta tek başına "Also" (cevaba giriş) dolgu sayılmaz: sonrasında da duraklama gerekir.
        if i == 0:
            pause_before = False
        next_hes = i + 1 < len(words) and hes[i + 1]
        prev_hes = i > 0 and hes[i - 1]
        if (pause_before and pause_after) or next_hes or prev_hes:
            flags[i] = True
    return flags


def _points(value: float, thresholds: list[float], higher_is_better: bool = True) -> int:
    lo, hi = thresholds
    if higher_is_better:
        return 2 if value >= hi else 1 if value >= lo else 0
    # Az olan iyi: thresholds = [kabul edilebilir üst sınır, iyi üst sınır]
    return 2 if value <= hi else 1 if value <= lo else 0


def fluency_band(
    *,
    words_per_minute: float,
    long_pauses_per_minute: float,
    fillers_per_minute: float,
    speaking_time_ratio: float,
    cfg: dict[str, Any] | None = None,
) -> tuple[FluencyBand, int]:
    b = (cfg or load_config())["band"]
    total = (
        _points(words_per_minute, b["words_per_minute"])
        + _points(long_pauses_per_minute, b["long_pauses_per_minute"], higher_is_better=False)
        + _points(fillers_per_minute, b["fillers_per_minute"], higher_is_better=False)
        + _points(speaking_time_ratio, b["speaking_time_ratio"])
    )
    if speaking_time_ratio < b["cap_ratio_below"]:
        return "niedrig", total
    if total >= b["hoch_from"]:
        return "hoch", total
    if total >= b["mittel_from"]:
        return "mittel", total
    return "niedrig", total


def compute_metrics(
    words: list[Word], answer_seconds: float, cfg: dict[str, Any] | None = None
) -> SpeechMetrics:
    """Kelime zaman damgalarından metrikler. `answer_seconds`: görevin konuşma süresi."""
    cfg = cfg or load_config()
    words = sorted((w for w in words if normalize(w.text)), key=lambda w: w.start)
    if not words:
        return SpeechMetrics(0.0, 0, 0.0, 0, 0, 0, 0.0, None, "niedrig", 0, [])

    flags = filler_flags(words, cfg)
    fillers = [normalize(w.text) for w, f in zip(words, flags, strict=True) if f]
    word_count = len(words) - len(fillers)

    speaking = max(0.0, words[-1].end - words[0].start)
    minutes = speaking / 60 if speaking > 0 else 0.0

    short_s, long_s = cfg["pauses"]["short_seconds"], cfg["pauses"]["long_seconds"]
    gaps = [b.start - a.end for a, b in pairwise(words)]
    pause_count = sum(1 for g in gaps if g > short_s)
    long_pause_count = sum(1 for g in gaps if g > long_s)

    probs = [w.probability for w in words if w.probability is not None]
    mean_conf = round(sum(probs) / len(probs), 3) if probs else None

    ratio = min(1.0, speaking / answer_seconds) if answer_seconds > 0 else 0.0
    wpm = word_count / minutes if minutes else 0.0
    per_min = (lambda n: n / minutes) if minutes else (lambda n: float(n))
    band, points = fluency_band(
        words_per_minute=wpm,
        long_pauses_per_minute=per_min(long_pause_count),
        fillers_per_minute=per_min(len(fillers)),
        speaking_time_ratio=ratio,
        cfg=cfg,
    )
    return SpeechMetrics(
        speaking_seconds=round(speaking, 2),
        word_count=word_count,
        words_per_minute=round(wpm, 1),
        pause_count=pause_count,
        long_pause_count=long_pause_count,
        filler_count=len(fillers),
        speaking_time_ratio=round(ratio, 3),
        mean_word_confidence=mean_conf,
        fluency_band=band,
        fluency_points=points,
        fillers=fillers,
    )
