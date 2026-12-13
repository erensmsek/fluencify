"""tools/tts_generate.py (P03-T05): senaryo okuma, ses birleştirme, transkript, tekrarlanabilirlik.

Gerçek Piper modeli kullanılmaz (indirme gerekir); yerine metinden ton üreten sahte bir motor.
"""

import hashlib
import math
import shutil
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

# API konteynerinde yalnızca api/ bağlı, tools/ yok (docker compose exec api pytest):
# orada bu testler atlanır. CI ve yerel çalıştırmada (repo kökü görünürken) çalışır.
tts = pytest.importorskip("tts_generate", reason="tools/ klasörü bu ortamda yok (API konteyneri)")

needs_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg yok")

CFG = {
    "ayarlar": {
        "sample_rate": 22050,
        "bitrate": "64k",
        "lead_in_ms": 100,
        "tail_ms": 100,
        "pause_ms": 300,
        "length_scale": 1.0,
        "loudnorm": "I=-16:TP=-1.5:LRA=11",
    },
    "roller": {
        "kadin_1": {"model": "de_DE-kerstin-medium", "cinsiyet": "K"},
        "kadin_2": {"model": "de_DE-ramona-low", "cinsiyet": "K"},
        "erkek_1": {"model": "de_DE-thorsten-medium", "cinsiyet": "E"},
    },
}


def fake_synth(calls: list | None = None):
    """Ses kimliğine göre frekans, metin uzunluğuna göre süre: deterministik ton (16 kHz)."""

    def synth(voice: str, text: str, length_scale: float):
        if calls is not None:
            calls.append((voice, text))
        rate = 16000
        freq = 150 + int(hashlib.md5(voice.encode()).hexdigest(), 16) % 150
        n = int(rate * 0.05 * len(text) * length_scale)
        pcm = b"".join(
            struct.pack("<h", int(8000 * math.sin(2 * math.pi * freq * i / rate))) for i in range(n)
        )
        return pcm, rate

    return synth


def _scenario(tmp_path: Path, body: str) -> Path:
    p = tmp_path / "hoe-test.yaml"
    p.write_text(body, encoding="utf-8")
    return p


DIALOG = """\
dialog: |
  Lena (K): Hallo Tom, hast du heute Abend Zeit?
  Tom (E): Leider nicht, ich muss für die Prüfung lernen.
  Mia (K): Ich komme mit!
  Lena (K): Super.
"""


def test_dialog_assigns_voices_by_gender_in_order(tmp_path):
    sc = tts.parse_scenario(_scenario(tmp_path, DIALOG), CFG)
    assert sc.id == "hoe-test"
    assert [(ln.speaker, ln.voice) for ln in sc.lines] == [
        ("Lena", "de_DE-kerstin-medium"),
        ("Tom", "de_DE-thorsten-medium"),
        ("Mia", "de_DE-ramona-low"),
        ("Lena", "de_DE-kerstin-medium"),
    ]
    assert sc.transcript().splitlines()[1] == "Tom: Leider nicht, ich muss für die Prüfung lernen."


def test_explicit_voice_and_role_override(tmp_path):
    body = "voices: {Tom: de_DE-karlsson-low, Lena: erkek_1}\n" + DIALOG
    sc = tts.parse_scenario(_scenario(tmp_path, body), CFG)
    assert sc.lines[0].voice == "de_DE-thorsten-medium"
    assert sc.lines[1].voice == "de_DE-karlsson-low"


def test_detailed_lines_format(tmp_path):
    body = """\
id: hoe6-0001
voices: {mod: erkek_1, prof: kadin_1}
names: {mod: Moderator}
lines:
  - {speaker: mod, text: "Herzlich willkommen.", pause_after_ms: 800}
  - {speaker: prof, text: "Vielen Dank."}
"""
    sc = tts.parse_scenario(_scenario(tmp_path, body), CFG)
    assert sc.id == "hoe6-0001"
    assert [ln.pause_after_ms for ln in sc.lines] == [800, 300]
    assert sc.transcript() == "Moderator: Herzlich willkommen.\nprof: Vielen Dank.\n"


@pytest.mark.parametrize(
    ("body", "msg"),
    [
        ("dialog: |\n  Lena: ohne Geschlecht\n", "okunamadı"),
        ("dialog: |\n  A (E): eins\n  B (E): zwei\n", "erkek sesi yok"),
        ("lines:\n  - {speaker: x, text: Hallo}\n", "voices"),
        ("voices: {x: gibt-es-nicht}\nlines:\n  - {speaker: x, text: Hallo}\n", "bilinmeyen ses"),
        ("id: leer\n", "'dialog' veya 'lines'"),
    ],
)
def test_scenario_errors_are_readable(tmp_path, body, msg):
    with pytest.raises(tts.ScenarioError, match=msg):
        tts.parse_scenario(_scenario(tmp_path, body), CFG)


@needs_ffmpeg
def test_same_input_same_output_and_manifest_skip(tmp_path, monkeypatch):
    monkeypatch.setattr(tts, "AUDIO_DIR", tmp_path / "audio")
    monkeypatch.setattr(tts, "MANIFEST", tmp_path / "audio" / "tts-manifest.json")
    path = _scenario(tmp_path, DIALOG)
    calls: list = []

    out = tts.generate(path, CFG, fake_synth(calls), out_dir=tmp_path / "audio")
    first = out.read_bytes()
    assert out.name == "hoe-test.mp3" and len(first) > 1000
    assert len(calls) == 4

    # Senaryo değişmedi: yeniden üretilmez.
    tts.generate(path, CFG, fake_synth(calls), out_dir=tmp_path / "audio")
    assert len(calls) == 4

    # Zorla yeniden üretim aynı baytları verir (tekrarlanabilir).
    tts.generate(path, CFG, fake_synth(calls), force=True, out_dir=tmp_path / "audio")
    assert out.read_bytes() == first


@needs_ffmpeg
def test_line_cache_resynthesizes_only_changed_lines(tmp_path):
    cache = tmp_path / "cache"
    calls: list = []
    sc = tts.parse_scenario(_scenario(tmp_path, DIALOG), CFG)
    pcm1, rate = tts.render(sc, fake_synth(calls), cache)
    assert len(calls) == 4
    changed = tts.parse_scenario(_scenario(tmp_path, DIALOG.replace("Super.", "Toll!")), CFG)
    tts.render(changed, fake_synth(calls), cache)
    assert calls[4:] == [("de_DE-kerstin-medium", "Toll!")]
    # Başta/sonda sessizlik ve satır arası duraklamalar süreye eklenir.
    speech = sum(int(16000 * 0.05 * len(ln.text)) for ln in sc.lines)
    assert len(pcm1) / 2 / rate > speech / 16000 + (100 + 100 + 3 * 300) / 1000 - 0.05


def test_transcript_written_and_comments_kept(tmp_path):
    pytest.importorskip("ruamel.yaml")
    task = tmp_path / "hoe-test-task.yaml"
    task.write_text(
        """\
id: hoe-test-task
# Bu yorum korunmalı.
stimulus:
  - id: s1
    kind: audio
    src: audio/hoe-test.mp3   # satır sonu yorumu
    transcript: "alt"
items: []
""",
        encoding="utf-8",
    )
    sc = tts.parse_scenario(_scenario(tmp_path, DIALOG), CFG)
    assert tts.write_transcript(task, sc) is True
    text = task.read_text(encoding="utf-8")
    assert "# Bu yorum korunmalı." in text and "# satır sonu yorumu" in text
    assert "transcript: |\n      Lena: Hallo Tom, hast du heute Abend Zeit?\n" in text
    assert tts.write_transcript(task, sc) is False  # değişiklik yoksa dosyaya dokunmaz


def test_transcript_needs_unambiguous_audio_stimulus(tmp_path):
    pytest.importorskip("ruamel.yaml")
    task = tmp_path / "t.yaml"
    task.write_text("id: t\nstimulus:\n  - {id: s1, kind: text, body: x}\n", encoding="utf-8")
    sc = tts.parse_scenario(_scenario(tmp_path, DIALOG), CFG)
    with pytest.raises(tts.ScenarioError, match="ses uyaranı"):
        tts.write_transcript(task, sc)


def test_repo_scenarios_match_their_tasks():
    """content/media/_sources altındaki her senaryonun transkripti görevdekiyle aynı olmalı."""
    cfg = tts.load_voice_config()
    for path in sorted((ROOT / "content" / "media" / "_sources").glob("*.yaml")):
        if path.name.endswith(".chart.yaml"):
            continue  # grafik tanımı (P03-T06)
        sc = tts.parse_scenario(path, cfg)
        assert (ROOT / "content" / "media" / "audio" / f"{sc.id}.mp3").is_file(), path.name
        if sc.task:
            import yaml

            task = yaml.safe_load(sc.task.read_text(encoding="utf-8"))
            stim = [s for s in task["stimulus"] if s.get("kind") == "audio"]
            assert stim[0]["transcript"] == sc.transcript(), (
                f"{path.name}: tts_generate.py çalıştırın"
            )
