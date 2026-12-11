"""Konuşma gönderimi: ses dosyası → wav → STT → transkript + akıcılık metrikleri (P05-T03).

Akış (04 §5):

1. `POST /api/submissions/speaking` ses dosyasını `SPEECH_UPLOAD_DIR` altına yazar (kuyruk).
2. Worker işi alır (`transcribing`), ffmpeg ile 16 kHz mono wav yapar, STT gateway'e verir.
3. Transkript boşsa veya 5 kelimeden azsa → `failed (NO_SPEECH)`; öğrenci yeniden kaydeder.
4. Transkript, süre ve metrikler kaydedilir, **ses dosyası silinir**, durum `analyzing` olur.
   Bu ara adım commit edilir: değerlendirme (T05) başarısız olup yeniden denenirse STT
   tekrarlanmaz (ses zaten silinmiştir).
5. Değerlendirme: `analyze_speaking` → `speaking_pipeline` (rubrik + LLM + sert kurallar, P05-T05).

Ses dosyası hiçbir durumda kalıcı değildir: başarılı STT'den sonra, yeniden denenemeyecek
hatada ve son denemede silinir; arada kalanları worker `purge_orphan_audio` ile temizler.
"""

from __future__ import annotations

import logging
import subprocess
import time
import uuid
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy.orm import Session

from app.ai import stt_gateway
from app.ai.speech_metrics import compute_metrics, normalize, trim_hallucinations
from app.attempts.models import Attempt
from app.content.models import TaskRow
from app.content.schema import Task
from app.core.config import get_settings
from app.submissions.models import (
    MAX_PROCESSING_ATTEMPTS,
    STATUS_ANALYZING,
    Feedback,
    SpeechMetricsRow,
    Submission,
)
from app.submissions.queue import JobError

log = logging.getLogger("app.submissions.speaking")

MIN_WORDS = 5
# Yeniden denemenin anlamı olmayan hatalar (ses yok veya bozuk): öğrenci yeniden kaydeder.
NOT_RETRYABLE = frozenset({"NO_SPEECH", "AUDIO_INVALID", "AUDIO_MISSING"})

Transcriber = Callable[[Path], stt_gateway.Transcript]


def upload_dir() -> Path:
    d = Path(get_settings().speech_upload_dir)
    d.mkdir(parents=True, exist_ok=True)
    return d


def new_audio_name(ext: str) -> str:
    """Tahmin edilemeyen dosya adı; yol bileşeni içermez."""
    return f"{uuid.uuid4().hex}.{ext}"


def audio_path(name: str) -> Path:
    # Yalnızca dosya adı saklanır; klasör dışına çıkılamaz.
    return upload_dir() / Path(name).name


def probe_duration(path: Path) -> float | None:
    """ffprobe ile süre (sn). Okunamayan dosyada None.

    MediaRecorder webm'lerinde başlıkta süre yazmaz; o zaman dosya bir kez çözülür ve son
    zaman damgası alınır (10 MB sınırıyla hızlıdır).
    """
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ]  # fmt: skip
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=30, check=True).stdout
        value = out.strip().splitlines()[0] if out.strip() else ""
        if value and value != "N/A":
            return float(value)
        # Süresiz webm: tüm dosyayı çözerek son zaman damgası
        cmd2 = ["ffmpeg", "-nostdin", "-v", "error", "-progress", "pipe:1", "-i", str(path)]
        res = subprocess.run([*cmd2, "-f", "null", "-"], capture_output=True, text=True, timeout=60)
        if res.returncode != 0:
            return None
        times = [
            line.split("=", 1)[1]
            for line in res.stdout.splitlines()
            if line.startswith("out_time_us=")
        ]
        return int(times[-1]) / 1_000_000 if times and times[-1].isdigit() else None
    except (subprocess.SubprocessError, OSError, ValueError, IndexError):
        return None


def convert_to_wav(src: Path, dst: Path) -> None:
    """Herhangi bir tarayıcı kaydını (webm/opus, mp4/aac, ogg) 16 kHz mono 16 bit wav yapar."""
    cmd = [
        "ffmpeg", "-nostdin", "-y", "-v", "error", "-i", str(src),
        "-ac", "1", "-ar", "16000", "-sample_fmt", "s16", str(dst),
    ]  # fmt: skip
    try:
        subprocess.run(cmd, capture_output=True, timeout=120, check=True)
    except (subprocess.SubprocessError, OSError) as exc:
        log.info("ffmpeg konnte %s nicht umwandeln: %s", src.name, exc)
        raise JobError("AUDIO_INVALID") from exc


def delete_audio(sub: Submission) -> None:
    if sub.audio_path:
        audio_path(sub.audio_path).unlink(missing_ok=True)
        sub.audio_path = None


def _load_task(db: Session, sub: Submission) -> Task:
    attempt = db.get(Attempt, sub.attempt_id)
    row = db.get(TaskRow, attempt.task_id) if attempt else None
    if row is None:
        raise JobError("TASK_NOT_FOUND")
    return Task.model_validate(row.content)


def _answer_seconds(task: Task) -> float:
    return float(task.timing.answer_seconds or get_settings().speech_max_seconds)


def _fail_without_audio(db: Session, sub: Submission, code: str) -> JobError:
    """Sesi siler, bunu commit eder (rollback'te geri gelmesin) ve hatayı döner."""
    delete_audio(sub)
    db.commit()
    return JobError(code)


def transcribe_submission(
    db: Session, sub: Submission, task: Task, transcriber: Transcriber | None = None
) -> None:
    """Adım 2–4. Başarılıysa transkript + metrikler kaydedilir ve commit edilir."""
    if not sub.audio_path or not audio_path(sub.audio_path).is_file():
        raise _fail_without_audio(db, sub, "AUDIO_MISSING")
    src = audio_path(sub.audio_path)
    wav = src.with_suffix(".16k.wav")
    try:
        try:
            convert_to_wav(src, wav)
        except JobError as exc:
            raise _fail_without_audio(db, sub, exc.code) from exc
        try:
            result = (transcriber or stt_gateway.transcribe)(wav)
        except stt_gateway.SttUnavailable as exc:
            log.warning("STT nicht verfügbar für %s: %s", sub.id, exc)
            if sub.attempts_count >= MAX_PROCESSING_ATTEMPTS:
                raise _fail_without_audio(db, sub, "STT_UNAVAILABLE") from exc
            raise JobError("STT_UNAVAILABLE") from exc
    finally:
        wav.unlink(missing_ok=True)

    words = trim_hallucinations(result.words, result.duration)
    text = result.text
    if len(words) < len(result.words):
        dropped = result.words[len(words)].text.strip()
        cut = text.rfind(dropped) if dropped else -1
        text = text[:cut].rstrip() if cut > 0 else text
    spoken = [w for w in words if normalize(w.text)]
    if len(text.split()) < MIN_WORDS or len(spoken) < MIN_WORDS:
        raise _fail_without_audio(db, sub, "NO_SPEECH")

    metrics = compute_metrics(spoken, _answer_seconds(task))
    row = SpeechMetricsRow.from_metrics(sub.id, metrics)
    row.details = {
        **row.details,
        "stt": {"provider": result.provider, "model": result.model, "ms": result.latency_ms},
        # Geri bildirim görünümü (T07) duraklamaları transkriptte göstermek için kullanır.
        "words": [[w.text, round(w.start, 2), round(w.end, 2)] for w in spoken],
    }
    db.query(SpeechMetricsRow).filter_by(submission_id=sub.id).delete()
    db.add(row)
    sub.transcript = text
    sub.duration_sec = result.duration if result.duration is not None else sub.duration_sec
    delete_audio(sub)
    sub.status = STATUS_ANALYZING
    sub.locked_at = datetime.now(UTC)
    db.commit()


def analyze_speaking(db: Session, sub: Submission, task: Task) -> Feedback:
    """Adım 5: rubrik + LLM değerlendirmesi (`speaking_pipeline`, P05-T05)."""
    from app.submissions.speaking_pipeline import handle_analysis

    db.refresh(sub, ["speech_metrics"])
    return handle_analysis(task, sub)


def handle_speaking(
    db: Session, sub: Submission, *, transcriber: Transcriber | None = None
) -> Feedback:
    """Worker işleyicisi (`queue.HANDLERS["speaking"]`)."""
    task = _load_task(db, sub)
    if sub.transcript is None:
        transcribe_submission(db, sub, task, transcriber)
    return analyze_speaking(db, sub, task)


def purge_orphan_audio(db: Session, *, now: float | None = None) -> int:
    """`speech_orphan_hours`'tan eski ses dosyalarını siler (çökme, yarım yükleme vb.)."""
    s = get_settings()
    limit = (now or time.time()) - s.speech_orphan_hours * 3600
    removed = 0
    for f in upload_dir().iterdir():
        if f.is_file() and f.stat().st_mtime < limit:
            f.unlink(missing_ok=True)
            removed += 1
    if removed:
        for sub in db.query(Submission).filter(Submission.audio_path.isnot(None)):
            if not audio_path(sub.audio_path).exists():
                sub.audio_path = None
        db.commit()
        log.info("%d verwaiste Audiodateien gelöscht.", removed)
    return removed
