"""tools/chart_generate.py (P03-T06): Almanca sayı biçimi, tanım okuma, görev YAML'ı, PNG."""

import hashlib
import sys
import textwrap
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

# API konteynerinde yalnızca api/ bağlı, tools/ yok: orada bu testler atlanır.
chart = pytest.importorskip(
    "chart_generate", reason="tools/ klasörü bu ortamda yok (API konteyneri)"
)


def _spec(tmp_path: Path, body: str, csv: str | None = None) -> Path:
    if csv is not None:
        (tmp_path / "daten.csv").write_text(textwrap.dedent(csv), encoding="utf-8")
    path = tmp_path / "beispiel.chart.yaml"
    path.write_text(textwrap.dedent(body), encoding="utf-8")
    return path


BAR = """
    type: bar
    title: "Anteil"
    x: Gruppe
    series: [A, B]
    unit: "%"
    data: daten.csv
"""
CSV = """
    Gruppe;A;B
    Eins;12,5;40
    Zwei;1.234;7
"""


@pytest.mark.parametrize(
    ("value", "expected"),
    [(12, "12"), (12.5, "12,5"), (1234.5, "1.234,5"), (1234567, "1.234.567"), (0.25, "0,25")],
)
def test_format_de(value, expected):
    assert chart.format_de(value) == expected


def test_value_label_has_space_before_unit():
    assert chart.value_label(12.5, "%") == "12,5 %"
    assert chart.value_label(3, None) == "3"
    assert chart.value_label(3, "%", decimals=1) == "3,0 %"


def test_load_spec_reads_semicolon_csv_with_german_numbers(tmp_path):
    spec = chart.load_spec(_spec(tmp_path, BAR, CSV))
    assert spec.id == "beispiel"
    assert spec.rows == [
        {"Gruppe": "Eins", "A": 12.5, "B": 40},
        {"Gruppe": "Zwei", "A": 1234, "B": 7},
    ]
    assert spec.alt_text().startswith("Balkendiagramm: Anteil. Eins: A 12,5 %, B 40 %")


def test_load_spec_inline_rows_and_errors(tmp_path):
    inline = """
        type: pie
        title: "Anteile"
        x: Art
        series: Wert
        data:
          - {Art: X, Wert: 60}
          - {Art: Y, Wert: 40}
    """
    spec = chart.load_spec(_spec(tmp_path, inline))
    assert spec.series == ["Wert"] and len(spec.rows) == 2

    with pytest.raises(chart.ChartError, match="type"):
        chart.load_spec(_spec(tmp_path, BAR.replace("type: bar", "type: radar"), CSV))
    with pytest.raises(chart.ChartError, match="sütunu yok"):
        chart.load_spec(_spec(tmp_path, BAR.replace("series: [A, B]", "series: [A, C]"), CSV))
    with pytest.raises(chart.ChartError, match="sayı değil"):
        chart.load_spec(_spec(tmp_path, BAR, CSV.replace("40", "viel")))
    with pytest.raises(chart.ChartError, match="tek değer"):
        chart.load_spec(_spec(tmp_path, BAR.replace("type: bar", "type: pie"), CSV))


def test_write_task_sets_src_data_and_alt(tmp_path):
    pytest.importorskip("ruamel.yaml")
    task = tmp_path / "aufgabe.yaml"
    task.write_text(
        textwrap.dedent(
            """\
            id: aufgabe
            stimulus:
              - id: s1
                kind: text
                body: "Text"
              # Grafik kommt vom Werkzeug
              - id: s2
                kind: chart
                title: "Grafik"
            """
        ),
        encoding="utf-8",
    )
    spec = chart.load_spec(_spec(tmp_path, BAR, CSV))
    spec.task = task
    assert chart.write_task(spec) is True
    assert chart.write_task(spec) is False  # ikinci çalıştırma: değişiklik yok
    text = task.read_text(encoding="utf-8")
    assert "# Grafik kommt vom Werkzeug" in text  # yorumlar korunur
    stim = yaml.safe_load(text)["stimulus"][1]
    assert stim["src"] == "charts/beispiel.png"
    assert stim["data"] == spec.rows
    assert stim["alt"].startswith("Balkendiagramm")


@pytest.mark.parametrize("kind", ["bar", "line", "pie"])
def test_render_is_deterministic_png(tmp_path, kind):
    pytest.importorskip("matplotlib")
    body = BAR.replace("type: bar", f"type: {kind}")
    if kind == "pie":
        body = body.replace("series: [A, B]", "series: B")
    spec = chart.load_spec(_spec(tmp_path, body, CSV))
    a, b = tmp_path / "a.png", tmp_path / "b.png"
    chart.render(spec, a)
    chart.render(spec, b)
    assert a.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
    assert hashlib.sha256(a.read_bytes()).digest() == hashlib.sha256(b.read_bytes()).digest()


def test_repo_chart_specs_are_valid():
    """content/media/_sources/*.chart.yaml tanımları okunabilir ve PNG'leri repoda."""
    specs = sorted((ROOT / "content" / "media" / "_sources").glob("*.chart.yaml"))
    assert specs
    for path in specs:
        spec = chart.load_spec(path)
        assert (ROOT / "content" / "media" / "charts" / f"{spec.id}.png").is_file(), path.name
        if spec.task:
            stim = next(
                s
                for s in yaml.safe_load(spec.task.read_text(encoding="utf-8"))["stimulus"]
                if s["kind"] == "chart"
            )
            assert stim["src"] == f"charts/{spec.id}.png"
            assert stim["data"] == spec.rows, f"{path.name}: görevdeki data güncel değil"
