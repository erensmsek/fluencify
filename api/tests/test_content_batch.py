"""İçerik ekibi teslim aracı (tools/import_content_batch.py) ve rehberdeki şablonlar."""

import importlib.util
from pathlib import Path

from app.content.loader import load_content

ROOT = Path(__file__).resolve().parents[2]
GUIDE = ROOT / "docs" / "icerik-ekibi-rehberi.md"


def _tool():
    spec = importlib.util.spec_from_file_location(
        "import_content_batch", ROOT / "tools" / "import_content_batch.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _templates() -> str:
    text = GUIDE.read_text(encoding="utf-8")
    return text.split("## 9. Şablonlar", 1)[1].split("## 10.", 1)[0]


def test_guide_templates_are_valid_content(tmp_path):
    """Rehberdeki şablonlar aynen teslim edilse yükleyiciden hatasız geçmeli."""
    batch = tmp_path / "teslim.txt"
    batch.write_text(_templates(), encoding="utf-8")
    content = tmp_path / "content"
    assert _tool().run([batch], content) == 0

    bundle = load_content(content, include_examples=False)
    assert bundle.errors == [], bundle.errors
    assert len(bundle.tasks) == 9
    assert "GEN-MC" in bundle.strategies
    assert (content / "decks" / "wohnen-a1.yaml").is_file()
    assert (content / "einstufung" / "einstufung-et-1.yaml").is_file()
    # sesi henüz olmayan dinleme görevi content dışına alınır
    assert (tmp_path / "content-inbox" / "hoeren" / "kg-001.yaml").is_file()


def test_batch_reports_bad_documents_and_keeps_existing(tmp_path):
    tool = _tool()
    content = tmp_path / "content"
    batch = tmp_path / "x.txt"
    batch.write_text(
        "```yaml\nid: ab-001\ntask_type: GEN-MC\nskill: grammatik\n```\n"
        "```yaml\nid: 'kein gültiger name'\ntask_type: GEN-MC\n```\n"
        "```yaml\nid: ab-002\nfoo: bar\n```\n",
        encoding="utf-8",
    )
    assert tool.run([batch], content) == 1
    target = content / "uebungen" / "grammatik" / "GEN-MC" / "ab-001.yaml"
    assert target.is_file()
    target.write_text("eski", encoding="utf-8")
    tool.run([batch], content)
    assert target.read_text(encoding="utf-8") == "eski"  # --overwrite olmadan ezilmez
