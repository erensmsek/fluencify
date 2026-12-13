"""OpenAI uyumlu küçük STT sunucusu (faster-whisper), P05-T03 yerel yedeği.

`POST /v1/audio/transcriptions` (multipart: file, model, language, prompt, temperature) →
`verbose_json`: text, duration, segments, words (word, start, end, probability).
Model ilk istekte indirilir (`small` ≈ 480 MB, `/models` volume'unda kalır).

Girdi: 16 kHz mono 16 bit wav (API worker'ı ffmpeg ile hazırlar). Ses diske yazılmaz:
bellekten okunur, yanıt dönünce bırakılır.
"""

import io
import os
import threading
import wave

import numpy as np
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from faster_whisper import WhisperModel

app = FastAPI(title="Fluencify STT (lokal)")

_models: dict[str, WhisperModel] = {}
_lock = threading.Lock()
ALLOWED = {"tiny", "base", "small", "medium"}
DEFAULT_MODEL = os.environ.get("STT_LOCAL_MODEL", "small")
THREADS = int(os.environ.get("STT_LOCAL_THREADS", "4"))


def _model(name: str) -> WhisperModel:
    name = name if name in ALLOWED else DEFAULT_MODEL
    with _lock:
        if name not in _models:
            _models[name] = WhisperModel(
                name, device="cpu", compute_type="int8", cpu_threads=THREADS
            )
        return _models[name]


def _read_wav(data: bytes) -> np.ndarray:
    """16 kHz mono 16 bit wav → float32 (-1…1). API'nin worker'ı her kaydı bu biçime çevirir;
    PyAV'ye (sürüm uyumsuzlukları) gerek kalmaz."""
    try:
        with wave.open(io.BytesIO(data)) as w:
            if w.getframerate() != 16000 or w.getnchannels() != 1 or w.getsampwidth() != 2:
                raise HTTPException(400, "Erwartet: WAV 16 kHz, mono, 16 Bit.")
            frames = w.readframes(w.getnframes())
    except (wave.Error, EOFError) as exc:
        raise HTTPException(400, "Keine gültige WAV-Datei.") from exc
    return np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "loaded": sorted(_models)}


@app.post("/v1/audio/transcriptions")
def transcriptions(
    file: UploadFile = File(...),
    model: str = Form(DEFAULT_MODEL),
    language: str = Form("de"),
    prompt: str | None = Form(None),
    temperature: float = Form(0.0),
) -> dict:
    audio = _read_wav(file.file.read())
    segments, info = _model(model).transcribe(
        audio,
        language=language,
        initial_prompt=prompt,
        temperature=temperature,
        word_timestamps=True,
        # VAD kapalı: duraklamalar (akıcılık metrikleri) olduğu gibi kalsın.
        vad_filter=False,
        condition_on_previous_text=False,
    )
    segs, words = [], []
    for s in segments:
        segs.append({"id": s.id, "start": s.start, "end": s.end, "text": s.text})
        for w in s.words or []:
            words.append(
                {"word": w.word, "start": w.start, "end": w.end, "probability": w.probability}
            )
    return {
        "task": "transcribe",
        "language": info.language,
        "duration": info.duration,
        "text": "".join(s["text"] for s in segs).strip(),
        "segments": segs,
        "words": words,
    }
