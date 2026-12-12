"""Konuşmayı yazıya çeviren (STT) gateway (P05-T03, 04 §5).

Sağlayıcılar `STT_PROVIDER_CHAIN` sırasıyla denenir (varsayılan `groq,local`):

- **groq**: Whisper large-v3, Groq ücretsiz kotası (`GROQ_API_KEY`, LLM ile aynı anahtar).
- **local**: faster-whisper (`small`, int8), `docker compose --profile stt-local` ile başlayan
  `stt-local` servisi (`infra/stt-local/`). Adres: `STT_LOCAL_URL`.

İkisi de OpenAI uyumlu `POST {base}/audio/transcriptions` (multipart) uç noktasıdır; yanıt
`verbose_json` (metin, segmentler, kelime zaman damgaları). Dolgu sözcükleri ("äh", "ähm")
Whisper tarafından sık sık atıldığı için başlangıç istemi (`prompt`) dolgu içeren bir cümledir.

Ses dosyası saklanmaz: çağıran (worker) transkripti kaydedince dosyayı siler.
"""

from __future__ import annotations

import hashlib
import logging
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

import httpx

from app.ai.speech_metrics import Word
from app.core.config import Settings, get_settings

log = logging.getLogger("app.ai.stt")

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
# Dolguları korumak için ilk istem (04 §5). Whisper istemin üslubunu taklit eder.
INITIAL_PROMPT = "Ähm, also, äh, ich denke, dass … hm, ja."


class SttUnavailable(Exception):
    """Zincirdeki hiçbir sağlayıcı yanıt vermedi."""


@dataclass
class Transcript:
    text: str
    words: list[Word]
    duration: float | None
    provider: str
    model: str
    latency_ms: int
    segments: list[dict] = field(default_factory=list)


@dataclass(frozen=True)
class SttProvider:
    name: str
    base_url: str
    model: str
    api_key: str = ""


def configured_providers(settings: Settings | None = None) -> list[SttProvider]:
    """Zincirdeki kullanılabilir sağlayıcılar (anahtarı/adresi boş olan atlanır)."""
    s = settings or get_settings()
    out: list[SttProvider] = []
    for name in (p.strip() for p in s.stt_provider_chain.split(",")):
        if name == "groq" and s.groq_api_key:
            out.append(SttProvider("groq", GROQ_BASE_URL, s.stt_groq_model, s.groq_api_key))
        elif name == "local" and s.stt_local_url:
            out.append(SttProvider("local", s.stt_local_url.rstrip("/"), s.stt_local_model))
        elif name and name not in ("groq", "local"):
            log.warning("Unbekannter STT-Anbieter %r wird übersprungen.", name)
    return out


def parse_verbose_json(data: dict) -> tuple[str, list[Word], list[dict], float | None]:
    """OpenAI/Groq `verbose_json` yanıtı → metin, kelimeler, segmentler, süre.

    Kelime düzeyi yoksa (eski sağlayıcı) segmentlerden kaba kelime zamanları türetilir:
    segment süresi kelimelere eşit bölünür. Duraklama ölçümü o zaman yalnızca segment arası
    boşlukları görür.
    """
    text = (data.get("text") or "").strip()
    segments = [
        {"start": float(s["start"]), "end": float(s["end"]), "text": str(s.get("text", "")).strip()}
        for s in data.get("segments") or []
    ]
    words: list[Word] = []
    for w in data.get("words") or []:
        token = str(w.get("word", "")).strip()
        if not token:
            continue
        prob = w.get("probability")
        words.append(
            Word(token, float(w["start"]), float(w["end"]), None if prob is None else float(prob))
        )
    if not words:
        for seg in segments:
            tokens = seg["text"].split()
            if not tokens:
                continue
            step = (seg["end"] - seg["start"]) / len(tokens)
            for i, tok in enumerate(tokens):
                start = seg["start"] + i * step
                words.append(Word(tok, start, start + step))
    duration = data.get("duration")
    return text, words, segments, None if duration is None else float(duration)


def _request(
    p: SttProvider, wav: bytes, timeout: float, transport: httpx.BaseTransport | None
) -> dict:
    headers = {"Authorization": f"Bearer {p.api_key}"} if p.api_key else {}
    data = {
        "model": p.model,
        "language": "de",
        "response_format": "verbose_json",
        "temperature": "0",
        "prompt": INITIAL_PROMPT,
        "timestamp_granularities[]": ["word", "segment"],
    }
    with httpx.Client(timeout=timeout, transport=transport) as client:
        res = client.post(
            f"{p.base_url}/audio/transcriptions",
            headers=headers,
            data=data,
            files={"file": ("audio.wav", wav, "audio/wav")},
        )
    res.raise_for_status()
    return res.json()


# --- Demo önbelleği (P07-T01) ---------------------------------------------------
# Yalnızca DEMO_MODE'da: aynı ses dosyası (ör. demo yedek kaydı) ikinci kez API'ye gitmez.
# Gerçek öğrenci kayıtlarının transkripti önbelleğe yazılmaz.
STT_TASK_KIND = "stt"


def audio_hash(wav: bytes) -> str:
    return hashlib.sha256(wav).hexdigest()


def stt_cache_key(wav_hash: str) -> str:
    return hashlib.sha256(f"stt|{wav_hash}".encode()).hexdigest()


def _demo_cache(s: Settings):
    if not (s.demo_mode and s.ai_cache_enabled):
        return None
    from app.ai.cache import DbCache

    return DbCache()


def _from_cache(response: dict) -> Transcript:
    return Transcript(
        text=response["text"],
        words=[Word(**w) for w in response["words"]],
        duration=response.get("duration"),
        provider=response["provider"],
        model=response["model"],
        latency_ms=0,
        segments=response.get("segments", []),
    )


def _to_cache(t: Transcript) -> dict:
    return {
        "text": t.text,
        "words": [asdict(w) for w in t.words],
        "duration": t.duration,
        "provider": t.provider,
        "model": t.model,
        "segments": t.segments,
    }


def transcribe(
    wav_path: Path,
    *,
    settings: Settings | None = None,
    transport: httpx.BaseTransport | None = None,
    cache=None,
) -> Transcript:
    """16 kHz mono wav dosyasını zincirdeki ilk çalışan sağlayıcıyla yazıya çevirir.

    DEMO_MODE'da (veya `cache` verilirse) sonuç ses içeriğinin hash'iyle önbelleğe alınır.
    """
    s = settings or get_settings()
    cache = cache if cache is not None else _demo_cache(s)
    wav = wav_path.read_bytes()
    wav_hash = audio_hash(wav)
    if cache is not None:
        entry = cache.get(stt_cache_key(wav_hash))
        if entry is not None:
            log.info("STT cache=hit provider=%s", entry.provider)
            return _from_cache(entry.response)
    providers = configured_providers(s)
    if not providers:
        raise SttUnavailable("Kein STT-Anbieter konfiguriert (GROQ_API_KEY / STT_LOCAL_URL).")
    errors: list[str] = []
    for p in providers:
        timeout = s.stt_timeout_seconds if p.name != "local" else s.stt_local_timeout_seconds
        t0 = time.monotonic()
        try:
            data = _request(p, wav, timeout, transport)
        except (httpx.HTTPError, ValueError) as exc:
            # 429 (kota), 5xx, zaman aşımı, bağlantı hatası: sıradaki sağlayıcı
            detail = (
                f"HTTP {exc.response.status_code}"
                if isinstance(exc, httpx.HTTPStatusError)
                else type(exc).__name__
            )
            log.warning("STT %s fehlgeschlagen: %s", p.name, detail)
            errors.append(f"{p.name}: {detail}")
            continue
        text, words, segments, duration = parse_verbose_json(data)
        latency = int((time.monotonic() - t0) * 1000)
        log.info("STT %s/%s: %d Wörter in %d ms", p.name, p.model, len(words), latency)
        result = Transcript(text, words, duration, p.name, p.model, latency, segments)
        if cache is not None:
            cache.put(
                key=stt_cache_key(wav_hash),
                input_hash=wav_hash,
                task_kind=STT_TASK_KIND,
                provider=p.name,
                model=p.model,
                response=_to_cache(result),
            )
        return result
    raise SttUnavailable("; ".join(errors))
