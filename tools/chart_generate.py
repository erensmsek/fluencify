"""Grafik tanımı + veri → sınav tarzında sade PNG (matplotlib, P03-T06).

Kullanım (repo kökünden):

    python tools/chart_generate.py content/media/_sources/ex-les7.chart.yaml
    python tools/chart_generate.py content/media/_sources/*.chart.yaml      # hepsi

Docker ile (matplotlib hazır gelir):

    docker compose --profile tools run --rm tools python tools/chart_generate.py content/media/_sources/ex-les7.chart.yaml

Tanım biçimi (docs/05-icerik-uretim-sureci.md §5):

    id: ex-les7                         # çıktı: content/media/charts/<id>.png (yoksa dosya adı)
    task: content/_examples/ex-les7.yaml  # src ve data buraya yazılır (isteğe bağlı)
    stimulus: s2                        # görevdeki grafik uyaranı (yoksa tek chart uyaranı)
    type: bar                           # bar | line | pie
    title: "Verkehrsmittel auf dem Weg zur Hochschule"
    x: Verkehrsmittel                   # kategori sütunu (pasta: dilim adları)
    series: ["vor 5 Jahren", "heute"]   # değer sütunları (pasta: tek sütun)
    y_label: "Anteil in Prozent"        # isteğe bağlı
    unit: "%"                           # değer etiketlerinin sonuna (isteğe bağlı)
    source: "Quelle: Befragung an einer Hochschule, 2026 (fiktive Daten)"
    data: ex-les7.csv                   # bu klasöre göre CSV veya JSON; ya da satır listesi

Çıktı: PNG ve (task verildiyse) görevin grafik uyaranında `src: charts/<id>.png` ile `data`
(satır listesi). LLM, SCH-2 değerlendirmesinde görsel yerine `data`yı okur (P04).
Etiketler Almanca, sayılar ondalık virgülle ("12,5 %"). Aynı girdi, aynı ortamda aynı PNG'yi verir
(PNG meta verisinde sürüm/tarih yok). Repoya girecek grafikler Docker `tools` servisiyle üretilir.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CHART_DIR = ROOT / "content" / "media" / "charts"
TYPES = ("bar", "line", "pie")

# Yazılar büyük: grafik dar sütunda (SCH-2 solda) ~500 px genişlikte gösterilir.
# Sade, sınav tarzı: tek vurgu rengi + griler; renk körlüğünde de ayırt edilir (açıklık farkı).
PALETTE = ["#1f3a5f", "#8a9bb0", "#4f6d8f", "#c3ccd6", "#2f2f2f", "#a7a7a7"]
INK = "#222222"
MUTED = "#666666"
GRID = "#d9d9d9"


class ChartError(ValueError):
    """Tanım veya veri hatası (kullanıcıya dosya adıyla gösterilir)."""


# ----------------------------------------------------------------------------- biçimlendirme


def format_de(value: float, decimals: int | None = None) -> str:
    """Almanca sayı biçimi: 1234.5 → "1.234,5", 12.0 → "12"."""
    if decimals is None:
        decimals = 0 if float(value).is_integer() else min(2, _decimals(value))
    s = f"{value:,.{decimals}f}"  # 1,234.50
    return s.replace(",", "\x00").replace(".", ",").replace("\x00", ".")


def _decimals(value: float) -> int:
    text = f"{value:.6f}".rstrip("0")
    return len(text.split(".")[1]) if "." in text else 0


def value_label(value: float, unit: str | None, decimals: int | None = None) -> str:
    """Değer etiketi: "12,5 %" (birimden önce boşluk, DIN 5008)."""
    text = format_de(value, decimals)
    return f"{text} {unit}" if unit else text


# ----------------------------------------------------------------------------- tanım


@dataclass
class ChartSpec:
    id: str
    type: str
    title: str
    x: str
    series: list[str]
    rows: list[dict]
    y_label: str | None = None
    unit: str | None = None
    source: str | None = None
    task: Path | None = None
    stimulus: str | None = None
    decimals: int | None = None
    extra: dict = field(default_factory=dict)

    def alt_text(self) -> str:
        """Ekran okuyucular için düz metin özeti (görevde alt yoksa kullanılır)."""
        parts = []
        for row in self.rows:
            values = ", ".join(
                f"{s} {value_label(row[s], self.unit, self.decimals)}"
                if len(self.series) > 1
                else value_label(row[s], self.unit, self.decimals)
                for s in self.series
            )
            parts.append(f"{row[self.x]}: {values}")
        kind = {"bar": "Balkendiagramm", "line": "Liniendiagramm", "pie": "Kreisdiagramm"}
        return f"{kind[self.type]}: {self.title}. " + "; ".join(parts) + "."


def _number(raw, where: str) -> float:
    if isinstance(raw, int | float) and not isinstance(raw, bool):
        return raw
    if isinstance(raw, str):
        text = raw.strip().replace(" ", "")
        # Almanca yazım da kabul: "1.234,5", "12,5" ve binlik noktalı "1.234" (= 1234).
        if "," in text or re.fullmatch(r"-?\d{1,3}(\.\d{3})+", text):
            text = text.replace(".", "").replace(",", ".")
        try:
            value = float(text)
        except ValueError:
            pass
        else:
            return int(value) if value.is_integer() else value
    raise ChartError(f"{where}: sayı değil: {raw!r}")


def _read_rows(data, base: Path) -> list[dict]:
    if isinstance(data, list):
        return data
    if not isinstance(data, str):
        raise ChartError("data: CSV/JSON dosya adı veya satır listesi olmalı")
    path = (base / data).resolve()
    if not path.is_file():
        raise ChartError(f"data: dosya yok: {path}")
    if path.suffix == ".json":
        rows = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(rows, list):
            raise ChartError(f"{path.name}: satır listesi bekleniyor")
        return rows
    if path.suffix == ".csv":
        lines = [ln for ln in path.read_text(encoding="utf-8-sig").splitlines() if ln.strip()]
        if not lines:
            raise ChartError(f"{path.name}: boş")
        # Almanca Excel ";" ile kaydeder (ondalık virgül yüzünden); ikisi de kabul.
        delimiter = ";" if lines[0].count(";") > lines[0].count(",") else ","
        return list(csv.DictReader(lines, delimiter=delimiter))
    raise ChartError(f"data: yalnızca .csv veya .json ({path.name})")


def load_spec(path: Path) -> ChartSpec:
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    known = {"id", "type", "title", "x", "series", "y_label", "unit", "source", "data", "task"}
    known |= {"stimulus", "decimals"}
    missing = [k for k in ("type", "title", "x", "series", "data") if not raw.get(k)]
    if missing:
        raise ChartError(f"eksik alan: {', '.join(missing)}")
    if raw["type"] not in TYPES:
        raise ChartError(f"type: {raw['type']!r}; olabilecekler: {', '.join(TYPES)}")
    series = raw["series"] if isinstance(raw["series"], list) else [raw["series"]]
    if raw["type"] == "pie" and len(series) != 1:
        raise ChartError("pasta grafikte tek değer sütunu olur (series)")

    rows = []
    for i, row in enumerate(_read_rows(raw["data"], path.parent)):
        if raw["x"] not in row:
            raise ChartError(f"satır {i + 1}: '{raw['x']}' sütunu yok")
        clean = {raw["x"]: str(row[raw["x"]]).strip()}
        for s in series:
            if s not in row:
                raise ChartError(f"satır {i + 1}: '{s}' sütunu yok")
            clean[s] = _number(row[s], f"satır {i + 1}, {s}")
        rows.append(clean)
    if not rows:
        raise ChartError("veri boş")
    if raw["type"] == "pie" and any(r[series[0]] < 0 for r in rows):
        raise ChartError("pasta grafikte negatif değer olmaz")

    task = raw.get("task")
    return ChartSpec(
        id=raw.get("id") or path.name.removesuffix(".chart.yaml").removesuffix(".yaml"),
        type=raw["type"],
        title=str(raw["title"]),
        x=raw["x"],
        series=[str(s) for s in series],
        rows=rows,
        y_label=raw.get("y_label"),
        unit=raw.get("unit"),
        source=raw.get("source"),
        task=(ROOT / task) if task else None,
        stimulus=raw.get("stimulus"),
        decimals=raw.get("decimals"),
        extra={k: v for k, v in raw.items() if k not in known},
    )


# ----------------------------------------------------------------------------- çizim


def render(spec: ChartSpec, out: Path) -> None:
    """PNG üretir. matplotlib yalnızca burada yüklenir (testler onsuz da çalışsın)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 14,
            "axes.edgecolor": GRID,
            "axes.labelcolor": INK,
            "xtick.color": INK,
            "ytick.color": MUTED,
            "text.color": INK,
            "svg.hashsalt": "fluencify",
        }
    )
    fig, ax = plt.subplots(figsize=(8, 5), dpi=150)
    labels = [r[spec.x] for r in spec.rows]

    if spec.type == "pie":
        values = [r[spec.series[0]] for r in spec.rows]
        total = sum(values) or 1
        _, texts, autotexts = ax.pie(
            values,
            labels=labels,
            colors=[PALETTE[i % len(PALETTE)] for i in range(len(values))],
            startangle=90,
            counterclock=False,
            autopct=lambda pct: value_label(pct * total / 100, spec.unit, spec.decimals),
            pctdistance=0.72,
            wedgeprops={"linewidth": 1.5, "edgecolor": "white"},
            textprops={"fontsize": 14},
        )
        for i, t in enumerate(autotexts):
            t.set_color("white" if i % len(PALETTE) in (0, 2, 4) else INK)
        ax.set_aspect("equal")
    else:
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.spines["left"].set_visible(False)
        ax.yaxis.grid(True, color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(axis="y", length=0)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: format_de(v)))
        n = len(spec.series)
        if spec.type == "bar":
            width = 0.8 / n
            for j, s in enumerate(spec.series):
                xs = [i + (j - (n - 1) / 2) * width for i in range(len(labels))]
                bars = ax.bar(
                    xs, [r[s] for r in spec.rows], width * 0.92, label=s, color=PALETTE[j]
                )
                ax.bar_label(
                    bars,
                    labels=[value_label(r[s], spec.unit, spec.decimals) for r in spec.rows],
                    padding=3,
                    fontsize=13,
                    color=INK,
                )
            ax.set_xticks(range(len(labels)), labels)
            ax.margins(y=0.12)
        else:  # line
            markers = ["o", "s", "^", "D", "v", "P"]
            for j, s in enumerate(spec.series):
                ys = [r[s] for r in spec.rows]
                ax.plot(labels, ys, marker=markers[j % 6], color=PALETTE[j], linewidth=2.2, label=s)
                for x, y in zip(labels, ys, strict=True):
                    ax.annotate(
                        value_label(y, spec.unit, spec.decimals),
                        (x, y),
                        textcoords="offset points",
                        xytext=(0, 8),
                        ha="center",
                        fontsize=13,
                    )
            ax.margins(y=0.15)
        if spec.y_label:
            ax.set_ylabel(spec.y_label)
        if n > 1:
            ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0, -0.1), ncol=min(n, 3))

    fig.suptitle(spec.title, x=0.02, ha="left", fontsize=17, fontweight="bold")
    if spec.source:
        fig.text(0.02, 0.015, spec.source, fontsize=11, color=MUTED, ha="left")
    fig.tight_layout(rect=(0, 0.05 if spec.source else 0, 1, 0.98))
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, format="png", facecolor="white", metadata={"Software": None})
    plt.close(fig)


# ----------------------------------------------------------------------------- görev YAML'ı


def write_task(spec: ChartSpec) -> bool:
    """Görevin grafik uyaranına `src` ve `data` (ve yoksa `alt`) yazar; yorumlar korunur."""
    from ruamel.yaml import YAML
    from ruamel.yaml.comments import CommentedMap, CommentedSeq

    y = YAML()
    y.preserve_quotes = True
    y.width = 4096
    y.indent(mapping=2, sequence=4, offset=2)
    doc = y.load(spec.task.read_text(encoding="utf-8"))
    charts = [s for s in doc.get("stimulus") or [] if s.get("kind") == "chart"]
    if spec.stimulus:
        charts = [s for s in charts if s.get("id") == spec.stimulus]
    if len(charts) != 1:
        raise ChartError(
            f"{spec.task}: grafik uyaranı bulunamadı (tanıma 'stimulus: <id>' ekleyin)"
        )
    stim = charts[0]
    rows = CommentedSeq()
    for r in spec.rows:
        m = CommentedMap(r)
        m.fa.set_flow_style()
        rows.append(m)
    changed = False
    src = f"charts/{spec.id}.png"
    if stim.get("src") != src:
        stim["src"] = src
        changed = True
    if [dict(r) for r in stim.get("data") or []] != spec.rows:
        stim["data"] = rows
        changed = True
    if not stim.get("alt"):
        stim["alt"] = spec.alt_text()
        changed = True
    if changed:
        with spec.task.open("w", encoding="utf-8") as f:
            y.dump(doc, f)
    return changed


# ----------------------------------------------------------------------------- ana akış


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("specs", nargs="+", type=Path, help="*.chart.yaml tanım dosyaları")
    parser.add_argument("--out-dir", type=Path, default=CHART_DIR)
    args = parser.parse_args(argv)

    failed = 0
    for path in args.specs:
        try:
            spec = load_spec(path)
            out = args.out_dir / f"{spec.id}.png"
            render(spec, out)
            note = ""
            if spec.task and write_task(spec):
                note = f" · {spec.task.relative_to(ROOT)} güncellendi"
            print(f"✓ {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}{note}")
        except ChartError as e:
            failed += 1
            print(f"✗ {path}: {e}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
