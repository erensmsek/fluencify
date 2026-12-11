"""Hören senaryosu → mp3 (Piper TTS, P03-T05).

Kullanım (repo kökünden):

    python tools/tts_generate.py content/media/_sources/ex-audio.yaml
    python tools/tts_generate.py content/media/_sources/*.yaml      # hepsi
    python tools/tts_generate.py --samples                           # ses örnekleri (seçim için)
    python tools/tts_generate.py --list-voices                       # Almanca Piper sesleri

Docker ile (ffmpeg ve Piper hazır gelir):

    docker compose --profile tools run --rm tools python tools/tts_generate.py content/media/_sources/ex-audio.yaml

Senaryo biçimi (docs/05-icerik-uretim-sureci.md §4). İki yazım da olur:

    id: ex-audio                               # yoksa dosya adı
    task: content/_examples/ex-audio.yaml      # transkript buraya yazılır (isteğe bağlı)
    stimulus: s1                               # yoksa görevdeki tek ses uyaranı
    dialog: |                                  # içerik ekibinin biçimi: "İsim (K/E): metin"
      Lena (K): Hallo Tom, hast du heute Abend Zeit?
      Tom (E): Leider nicht, ich muss lernen.

    # veya ayrıntılı biçim:
    voices: {mod: erkek_1, prof: de_DE-kerstin-medium}   # rol (tools/voices.yaml) veya Piper sesi
    names: {mod: Moderator, prof: Professorin}           # transkriptte görünen ad
    lines:
      - {speaker: mod, text: "Herzlich willkommen …", pause_after_ms: 400}
      - {speaker: prof, text: "Vielen Dank …"}

Çıktı: content/media/audio/<id>.mp3 ve (task verildiyse) görevin `stimulus.transcript` alanı.
Aynı girdi, aynı ortamda aynı çıktıyı verir (ffmpeg sürümü farklıysa baytlar değişebilir). Repoya
girecek sesler Docker `tools` servisiyle üretilir; bu servis ekibin referans ortamıdır. Satırlar
girdinin özetiyle önbelleğe alınır ve senaryo değişmediyse mp3 yeniden üretilmez
(`content/media/audio/tts-manifest.json`). Yeniden üretmek için --force.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
VOICES_FILE = ROOT / "tools" / "voices.yaml"
AUDIO_DIR = ROOT / "content" / "media" / "audio"
MANIFEST = AUDIO_DIR / "tts-manifest.json"
GENERATOR_VERSION = 1  # çıktıyı etkileyen bir değişiklikte artırılır (önbellek geçersizleşir)

SEED = 20261210  # Piper modelindeki gürültü üreteçlerinin tohumu (tekrarlanabilir çıktı)
HF_BASE = "https://huggingface.co/rhasspy/piper-voices/resolve/main"
DIALOG_LINE = re.compile(r"^\s*(?P<name>[^:()]+?)\s*\((?P<g>[KkEe])\)\s*:\s*(?P<text>.+?)\s*$")

SAMPLE_TEXT = (
    "Guten Tag. Ich möchte mich für das Sommersemester zurückmelden. "
    "Die Frist endet am fünfzehnten Februar, danach kostet es zwanzig Euro."
)


class ScenarioError(ValueError):
    """Senaryo dosyasındaki, kullanıcıya gösterilecek hata."""


# ----------------------------------------------------------------------------- veri


@dataclass
class Line:
    speaker: str  # transkriptte görünen ad
    voice: str  # Piper ses kimliği
    text: str
    pause_after_ms: int


@dataclass
class Scenario:
    id: str
    lines: list[Line]
    length_scale: float
    task: Path | None = None
    stimulus: str | None = None
    settings: dict = field(default_factory=dict)

    def transcript(self) -> str:
        return "\n".join(f"{ln.speaker}: {ln.text}" for ln in self.lines) + "\n"

    def digest(self) -> str:
        """Çıktıyı belirleyen her şeyin özeti (satırlar, sesler, hız, ses ayarları)."""
        payload = {
            "v": GENERATOR_VERSION,
            "lines": [[ln.voice, ln.text, ln.pause_after_ms] for ln in self.lines],
            "length_scale": self.length_scale,
            "settings": self.settings,
        }
        return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def load_voice_config(path: Path = VOICES_FILE) -> dict:
    cfg = yaml.safe_load(path.read_text(encoding="utf-8"))
    cfg.setdefault("ayarlar", {})
    cfg.setdefault("roller", {})
    return cfg


def _role_order(cfg: dict, gender: str) -> list[str]:
    return [
        name for name, r in cfg["roller"].items() if str(r.get("cinsiyet", "")).upper() == gender
    ]


def _resolve_voice(ref: str, cfg: dict) -> str:
    """Rol adı (kadin_1) veya doğrudan Piper ses kimliği (de_DE-…) → Piper ses kimliği."""
    if ref in cfg["roller"]:
        return cfg["roller"][ref]["model"]
    if re.fullmatch(r"[a-z]{2}_[A-Z]{2}-[\w]+-[\w]+", ref):
        return ref
    raise ScenarioError(f"bilinmeyen ses veya rol: '{ref}' (tools/voices.yaml › roller)")


def parse_scenario(path: Path, cfg: dict) -> Scenario:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as e:
        raise ScenarioError(f"{path}: YAML okunamadı: {e}") from e
    settings = cfg["ayarlar"]
    default_pause = int(settings.get("pause_ms", 450))
    explicit = data.get("voices") or {}
    names = data.get("names") or {}
    lines: list[Line] = []

    if "dialog" in data and "lines" in data:
        raise ScenarioError(f"{path}: 'dialog' ve 'lines' birlikte kullanılamaz")

    if "dialog" in data:
        queues = {g: _role_order(cfg, g) for g in ("K", "E")}
        assigned: dict[str, str] = {}
        for n, raw in enumerate(str(data["dialog"]).splitlines(), start=1):
            if not raw.strip():
                continue
            m = DIALOG_LINE.match(raw)
            if not m:
                raise ScenarioError(
                    f"{path}: dialog satırı {n} okunamadı (beklenen: 'İsim (K): metin' veya 'İsim (E): metin'): {raw.strip()!r}"
                )
            name, gender, text = m["name"].strip(), m["g"].upper(), m["text"]
            if name not in assigned:
                if name in explicit:
                    assigned[name] = _resolve_voice(str(explicit[name]), cfg)
                else:
                    if not queues[gender]:
                        label = "kadın" if gender == "K" else "erkek"
                        raise ScenarioError(
                            f"{path}: yeterli {label} sesi yok (tools/voices.yaml); '{name}' için 'voices:' ile ses seçin"
                        )
                    assigned[name] = _resolve_voice(queues[gender].pop(0), cfg)
            lines.append(Line(name, assigned[name], text, default_pause))
    elif "lines" in data:
        for n, item in enumerate(data["lines"] or [], start=1):
            if not isinstance(item, dict) or not item.get("speaker") or not item.get("text"):
                raise ScenarioError(f"{path}: lines[{n}] için 'speaker' ve 'text' gerekli")
            key = str(item["speaker"])
            if key not in explicit:
                raise ScenarioError(
                    f"{path}: '{key}' konuşmacısının sesi 'voices:' içinde tanımlı değil"
                )
            lines.append(
                Line(
                    str(names.get(key, key)),
                    _resolve_voice(str(explicit[key]), cfg),
                    str(item["text"]).strip(),
                    int(item.get("pause_after_ms", default_pause)),
                )
            )
    else:
        raise ScenarioError(f"{path}: 'dialog' veya 'lines' gerekli")

    if not lines:
        raise ScenarioError(f"{path}: senaryoda hiç satır yok")
    task = data.get("task")
    return Scenario(
        id=str(data.get("id") or path.stem),
        lines=lines,
        length_scale=float(data.get("length_scale", settings.get("length_scale", 1.0))),
        task=(ROOT / task) if task else None,
        stimulus=data.get("stimulus"),
        settings={k: settings[k] for k in sorted(settings)},
    )


# ----------------------------------------------------------------------------- ses motoru

# (piper ses kimliği, metin, length_scale) → (mono int16 PCM, örnekleme hızı)
Synth = Callable[[str, str, float], tuple[bytes, int]]


def voices_dir() -> Path:
    return Path(os.environ.get("PIPER_VOICES_DIR", Path.home() / ".cache" / "fluencify" / "piper"))


def _voice_url(voice: str, ext: str) -> str:
    lang, name, quality = voice.split("-", 2)
    family = lang.split("_")[0]
    return f"{HF_BASE}/{family}/{lang}/{name}/{quality}/{voice}{ext}?download=true"


def ensure_voice(voice: str) -> Path:
    """Piper modelini (yoksa) Hugging Face'ten indirir; .onnx yolunu döndürür."""
    folder = voices_dir()
    folder.mkdir(parents=True, exist_ok=True)
    model = folder / f"{voice}.onnx"
    for ext in (".onnx", ".onnx.json"):
        target = folder / f"{voice}{ext}"
        if target.is_file() and target.stat().st_size > 0:
            continue
        print(f"  indiriliyor: {voice}{ext}")
        tmp = target.with_suffix(target.suffix + ".part")
        with (
            urllib.request.urlopen(_voice_url(voice, ext), timeout=120) as res,
            tmp.open("wb") as f,
        ):
            shutil.copyfileobj(res, f)
        tmp.rename(target)
    return model


def seeded_model(voice: str) -> Path:
    """Modelin rastgele gürültü düğümlerine sabit tohum ekler (tekrarlanabilir çıktı).

    Piper (VITS) modeli konuşmayı doğal kılmak için iki `RandomNormalLike` düğümü kullanır;
    tohumsuz oldukları için her sentez biraz farklı çıkar. Gürültüyü kapatmak (noise_scale=0)
    sesi düzleştirir; bunun yerine düğümlere `seed` verilir ve sonuç `<ses>.seeded.onnx`
    olarak saklanır.
    """
    original = ensure_voice(voice)
    seeded = original.with_name(f"{voice}.seed{SEED}.onnx")
    if seeded.is_file():
        return seeded
    import onnx
    from onnx import helper

    model = onnx.load(str(original))
    patched = 0
    for node in model.graph.node:
        if node.op_type in (
            "RandomNormalLike",
            "RandomNormal",
            "RandomUniformLike",
            "RandomUniform",
        ):
            for attr in list(node.attribute):
                if attr.name == "seed":
                    node.attribute.remove(attr)
            node.attribute.append(helper.make_attribute("seed", float(SEED)))
            patched += 1
    tmp = seeded.with_suffix(".part")
    onnx.save(model, str(tmp))
    tmp.rename(seeded)
    print(f"  tohumlu model hazırlandı: {seeded.name} ({patched} düğüm)")
    return seeded


def piper_synth() -> Synth:
    try:
        from piper_tts import PiperVoice, SynthesisConfig
    except ImportError:  # piper-tts < 1.9
        try:
            from piper import PiperVoice, SynthesisConfig  # type: ignore[no-redef]
        except ImportError as e:
            raise SystemExit(
                "Piper kurulu değil: pip install -r tools/requirements-tools.txt "
                "(veya Docker: docker compose --profile tools run --rm tools …)"
            ) from e

    def synth(voice: str, text: str, length_scale: float) -> tuple[bytes, int]:
        # Her satır için oturum yeniden açılır: tohumlu gürültü üreteci her satırda baştan
        # başlar, böylece satır sırasından ve önbellekten bağımsız olarak aynı ses çıkar.
        model = seeded_model(voice)
        v = PiperVoice.load(model, config_path=ensure_voice(voice).with_suffix(".onnx.json"))
        pcm = bytearray()
        rate = 0
        for chunk in v.synthesize(text, SynthesisConfig(length_scale=length_scale)):
            rate = chunk.sample_rate
            pcm += chunk.audio_int16_bytes
        return bytes(pcm), rate

    return synth


# ----------------------------------------------------------------------------- ses işleme


def _ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if not exe:
        raise SystemExit("ffmpeg bulunamadı. Kurun veya Docker 'tools' servisini kullanın.")
    return exe


def _run(args: list[str], data: bytes | None = None) -> bytes:
    res = subprocess.run(args, input=data, capture_output=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(res.stderr.decode(errors="replace")[-800:])
    return res.stdout


def resample(pcm: bytes, rate_in: int, rate_out: int) -> bytes:
    if rate_in == rate_out:
        return pcm
    return _run(
        [_ffmpeg(), "-v", "error", "-f", "s16le", "-ar", str(rate_in), "-ac", "1", "-i", "-",
         "-af", f"aresample={rate_out}", "-f", "s16le", "-ar", str(rate_out), "-ac", "1", "-"],
        pcm,
    )  # fmt: skip


def silence(ms: int, rate: int) -> bytes:
    return b"\x00\x00" * int(rate * ms / 1000)


def encode_mp3(pcm: bytes, rate: int, out: Path, loudnorm: str, bitrate: str) -> None:
    """Ses düzeyini normalleştirir ve meta veri/zaman damgası olmadan mp3 yazar (tekrarlanabilir)."""
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp_out = Path(tmp) / "out.mp3"
        _run(
            [_ffmpeg(), "-v", "error", "-y", "-f", "s16le", "-ar", str(rate), "-ac", "1", "-i", "-",
             "-af", f"loudnorm={loudnorm},aresample={rate}", "-ac", "1", "-ar", str(rate),
             "-c:a", "libmp3lame", "-b:a", bitrate, "-map_metadata", "-1", "-id3v2_version", "0",
             "-write_xing", "0", "-fflags", "+bitexact", "-flags:a", "+bitexact", str(tmp_out)],
            pcm,
        )  # fmt: skip
        shutil.move(str(tmp_out), out)


def line_cache_dir() -> Path:
    return voices_dir() / "cache"


def render(scenario: Scenario, synth: Synth, cache: Path | None = None) -> tuple[bytes, int]:
    """Bütün satırları sentezleyip duraklamalarla birleştirir (mono int16 PCM)."""
    s = scenario.settings
    rate = int(s.get("sample_rate", 22050))
    pcm = bytearray(silence(int(s.get("lead_in_ms", 500)), rate))
    for i, ln in enumerate(scenario.lines):
        key = hashlib.sha256(
            json.dumps([GENERATOR_VERSION, ln.voice, ln.text, scenario.length_scale, rate]).encode()
        ).hexdigest()
        cached = cache / f"{key}.pcm" if cache else None
        if cached and cached.is_file():
            data = cached.read_bytes()
        else:
            raw, raw_rate = synth(ln.voice, ln.text, scenario.length_scale)
            data = resample(raw, raw_rate, rate)
            if cached:
                cached.parent.mkdir(parents=True, exist_ok=True)
                cached.write_bytes(data)
        pcm += data
        last = i == len(scenario.lines) - 1
        pcm += silence(int(s.get("tail_ms", 700)) if last else ln.pause_after_ms, rate)
    return bytes(pcm), rate


# ----------------------------------------------------------------------------- görev dosyası


def write_transcript(task_path: Path, scenario: Scenario) -> bool:
    """Görev YAML'ındaki ses uyaranının `transcript` alanını günceller (yorumlar korunur)."""
    from ruamel.yaml import YAML
    from ruamel.yaml.scalarstring import LiteralScalarString

    y = YAML()
    y.preserve_quotes = True
    y.width = 4096
    y.indent(mapping=2, sequence=4, offset=2)
    doc = y.load(task_path.read_text(encoding="utf-8"))
    audio = [s for s in doc.get("stimulus") or [] if s.get("kind") == "audio"]
    if scenario.stimulus:
        audio = [s for s in audio if s.get("id") == scenario.stimulus]
    if len(audio) != 1:
        raise ScenarioError(
            f"{task_path}: transkriptin yazılacağı ses uyaranı bulunamadı "
            f"({'stimulus: ' + scenario.stimulus if scenario.stimulus else 'birden fazla veya hiç yok; senaryoya stimulus: ekleyin'})"
        )
    stim = audio[0]
    expected_src = f"audio/{scenario.id}.mp3"
    if stim.get("src") != expected_src:
        print(f"  uyarı: görevdeki src '{stim.get('src')}', üretilen dosya '{expected_src}'")
    new = scenario.transcript()
    if str(stim.get("transcript") or "") == new:
        return False
    stim["transcript"] = LiteralScalarString(new)
    with task_path.open("w", encoding="utf-8") as f:
        y.dump(doc, f)
    return True


# ----------------------------------------------------------------------------- ana akış


def _load_manifest() -> dict:
    return json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.is_file() else {}


def _save_manifest(m: dict) -> None:
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(
        json.dumps(m, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def generate(
    path: Path,
    cfg: dict,
    synth: Synth,
    *,
    force: bool = False,
    out_dir: Path = AUDIO_DIR,
    cache: Path | None = None,
) -> Path:
    scenario = parse_scenario(path, cfg)
    out = out_dir / f"{scenario.id}.mp3"
    manifest = _load_manifest() if out_dir == AUDIO_DIR else {}
    digest = scenario.digest()
    if not force and out.is_file() and manifest.get(scenario.id) == digest:
        print(
            f"= {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}: güncel (senaryo değişmedi)"
        )
    else:
        pcm, rate = render(scenario, synth, cache)
        s = scenario.settings
        encode_mp3(
            pcm,
            rate,
            out,
            str(s.get("loudnorm", "I=-16:TP=-1.5:LRA=11")),
            str(s.get("bitrate", "64k")),
        )
        seconds = len(pcm) / 2 / rate
        print(
            f"✓ {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}: {seconds:.1f} sn, {len(scenario.lines)} satır"
        )
        if out_dir == AUDIO_DIR:
            manifest[scenario.id] = digest
            _save_manifest(manifest)
    if scenario.task and write_transcript(scenario.task, scenario):
        print(f"  transkript yazıldı: {scenario.task.relative_to(ROOT)}")
    return out


def make_samples(cfg: dict, synth: Synth, out_dir: Path) -> list[Path]:
    """Her rol için aynı örnek cümleyi seslendirir (sesleri dinleyip seçmek için)."""
    paths = []
    for role, r in cfg["roller"].items():
        sc = Scenario(
            id=f"ornek-{role}-{r['model']}",
            lines=[Line(role, r["model"], SAMPLE_TEXT, 0)],
            length_scale=float(cfg["ayarlar"].get("length_scale", 1.0)),
            settings=cfg["ayarlar"],
        )
        pcm, rate = render(sc, synth, line_cache_dir())
        out = out_dir / f"{sc.id}.mp3"
        encode_mp3(
            pcm,
            rate,
            out,
            str(cfg["ayarlar"].get("loudnorm")),
            str(cfg["ayarlar"].get("bitrate", "64k")),
        )
        print(f"✓ {out}")
        paths.append(out)
    return paths


def list_voices() -> None:
    with urllib.request.urlopen(f"{HF_BASE}/voices.json?download=true", timeout=60) as res:
        data = json.load(res)
    for key, v in sorted(data.items()):
        if key.startswith("de_"):
            print(f"{key:40} kalite={v['quality']:7} konuşmacı={v['num_speakers']}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Hören senaryosu → mp3 (Piper TTS)")
    ap.add_argument("scenarios", nargs="*", type=Path, help="content/media/_sources/<id>.yaml")
    ap.add_argument("--force", action="store_true", help="senaryo değişmemiş olsa da yeniden üret")
    ap.add_argument("--samples", action="store_true", help="her ses için örnek mp3 üret")
    ap.add_argument(
        "--samples-dir", type=Path, default=ROOT / "tts-ornekler", help="örneklerin klasörü"
    )
    ap.add_argument("--list-voices", action="store_true", help="Almanca Piper seslerini listele")
    args = ap.parse_args(argv)

    if args.list_voices:
        list_voices()
        return 0
    cfg = load_voice_config()
    if args.samples:
        make_samples(cfg, piper_synth(), args.samples_dir)
        return 0
    if not args.scenarios:
        ap.print_help()
        return 2
    # _sources/ grafik tanımlarını da (*.chart.yaml, tools/chart_generate.py) içerir: atlanır.
    scenarios = [p for p in args.scenarios if not p.name.endswith(".chart.yaml")]
    if not scenarios:
        print("ses senaryosu yok (*.chart.yaml dosyaları chart_generate.py ile üretilir)")
        return 2
    synth = piper_synth()
    failed = 0
    for path in scenarios:
        try:
            generate(path.resolve(), cfg, synth, force=args.force, cache=line_cache_dir())
        except ScenarioError as e:
            print(f"✗ {e}", file=sys.stderr)
            failed += 1
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
