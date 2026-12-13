"""KI-Bewertung kalibrasyonu (P04-T02, 04 §3).

`content/calibration/kal-*.yaml` setini (öğrenci metni + beklenen puan) aday modellerle gerçek
yazma hattından (`evaluate_writing`: ön kontrol → LanguageTool → LLM → sert kurallar) geçirir ve
her model için raporlar:

- Başarı oranı (geçerli JSON → puan; onarım turu dahil, sağlayıcı hatası = başarısız)
- Beklenen puana uyum (± 1) ve aynı banda düşme (0–1 / 2–3 / 4–5)
- Tutarlılık: aynı metne tekrarlarda en yüksek − en düşük puan ≤ 1
- Ortalama gecikme

Kullanım (api konteynerinde; kısayol: `python tools/eval_feedback.py`):

    python -m app.ai.calibration [--models groq,groq_alt,cloudflare] [--repeats 1] [--only kal-01,kal-02]
                                 [--pause 6] [--json out.json]

Her model tek başına (yedeksiz) çalışır, önbellek kapalıdır. Ücretsiz kotalar için `--pause`.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from pydantic import BaseModel, Field

from app.ai.llm_gateway import LLMGateway, load_providers
from app.ai.rubric import count_words
from app.content.loader import load_content
from app.core.config import get_settings
from app.submissions.queue import JobError
from app.submissions.writing_pipeline import evaluate_writing

BANDS = ((0, 1), (2, 3), (4, 5))


class CalibrationItem(BaseModel):
    id: str
    task_id: str
    expected_score: int = Field(ge=0, le=5)
    written_level: str | None = None
    rationale: str
    text: str = Field(min_length=1)


def band(score: int) -> int:
    """0–1 → 0, 2–3 → 1, 4–5 → 2."""
    return next(i for i, (lo, hi) in enumerate(BANDS) if lo <= score <= hi)


def load_set(directory: Path) -> list[CalibrationItem]:
    items = []
    for path in sorted(directory.glob("kal-*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        item = CalibrationItem.model_validate(data)
        if item.id != path.stem:
            raise ValueError(f"{path.name}: id '{item.id}' dosya adıyla aynı olmalı")
        items.append(item)
    return items


@dataclass
class Run:
    item_id: str
    expected: int
    scores: list[int] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    latencies: list[float] = field(default_factory=list)

    @property
    def median(self) -> int | None:
        return round(statistics.median(self.scores)) if self.scores else None


@dataclass
class ModelReport:
    model: str
    runs: list[Run]

    @property
    def attempts(self) -> int:
        return sum(len(r.scores) + len(r.errors) for r in self.runs)

    @property
    def success_rate(self) -> float:
        return sum(len(r.scores) for r in self.runs) / self.attempts if self.attempts else 0.0

    def _scored(self) -> list[Run]:
        return [r for r in self.runs if r.scores]

    @property
    def within_one(self) -> float:
        scored = self._scored()
        return sum(abs(r.median - r.expected) <= 1 for r in scored) / len(scored) if scored else 0.0

    @property
    def same_band(self) -> float:
        scored = self._scored()
        return (
            sum(band(r.median) == band(r.expected) for r in scored) / len(scored) if scored else 0.0
        )

    @property
    def consistency(self) -> float | None:
        repeated = [r for r in self.runs if len(r.scores) >= 2]
        if not repeated:
            return None
        return sum(max(r.scores) - min(r.scores) <= 1 for r in repeated) / len(repeated)

    @property
    def mean_latency(self) -> float | None:
        lat = [x for r in self.runs for x in r.latencies]
        return statistics.mean(lat) if lat else None

    @property
    def bias(self) -> float | None:
        """Ortalama (model − beklenen): + cömert, − sert."""
        scored = self._scored()
        return statistics.mean(r.median - r.expected for r in scored) if scored else None


def _pct(x: float | None) -> str:
    return "–" if x is None else f"{x * 100:.0f} %"


def markdown(reports: list[ModelReport]) -> str:
    lines = [
        "| Model | Başarı | ±1 uyum | Aynı bant | Tutarlılık | Sapma | Ort. süre |",
        "|---|---|---|---|---|---|---|",
    ]
    for rep in reports:
        lat = "–" if rep.mean_latency is None else f"{rep.mean_latency:.1f} sn"
        bias = "–" if rep.bias is None else f"{rep.bias:+.2f}"
        lines.append(
            f"| {rep.model} | {_pct(rep.success_rate)} | {_pct(rep.within_one)} | {_pct(rep.same_band)} "
            f"| {_pct(rep.consistency)} | {bias} | {lat} |"
        )
    ids = [r.item_id for r in reports[0].runs] if reports else []
    lines += ["", "| Metin | Beklenen | " + " | ".join(r.model for r in reports) + " |"]
    lines.append("|---|---|" + "---|" * len(reports))
    for i, item_id in enumerate(ids):
        cells = []
        for rep in reports:
            run = rep.runs[i]
            cell = "/".join(map(str, run.scores)) or "–"
            if run.errors:
                cell += f" ({len(run.errors)}× {run.errors[0]})"
            cells.append(cell)
        lines.append(f"| {item_id} | {reports[0].runs[i].expected} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def run_model(
    model: str, items: list[CalibrationItem], tasks: dict, repeats: int, pause: float
) -> ModelReport:
    settings = get_settings().model_copy(update={"llm_provider_chain": model})
    providers = load_providers(settings)
    if not providers:
        raise SystemExit(f"{model}: sağlayıcı etkin değil (anahtar .env'de yok mu?)")
    gateway = LLMGateway(providers, cache=None)
    runs = []
    for item in items:
        run = Run(item.id, item.expected_score)
        for _ in range(repeats):
            start = time.monotonic()
            try:
                feedback = evaluate_writing(
                    tasks[item.task_id], item.text, llm=gateway.complete_json
                )
                run.scores.append(int(feedback.score))
                run.latencies.append(time.monotonic() - start)
                result = str(feedback.score)
            except JobError as exc:
                run.errors.append(exc.code)
                result = exc.code
            elapsed = time.monotonic() - start
            print(
                f"  {model:<11} {item.id} beklenen {item.expected_score} → {result} ({elapsed:.1f} sn)",
                flush=True,
            )
            if pause:
                time.sleep(pause)
        runs.append(run)
    return ModelReport(model, runs)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--models", default="groq,groq_alt,cloudflare")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--only", default="", help="virgülle kal-id'leri")
    parser.add_argument("--pause", type=float, default=6.0)
    parser.add_argument("--json", default="", help="ham sonuçları bu dosyaya yaz")
    args = parser.parse_args(argv)

    settings = get_settings()
    content_dir = Path(settings.content_dir)
    items = load_set(content_dir / "calibration")
    if args.only:
        wanted = set(args.only.split(","))
        items = [i for i in items if i.id in wanted]
    tasks = load_content(content_dir, include_examples=True).tasks
    missing = [i.id for i in items if i.task_id not in tasks]
    if missing:
        raise SystemExit(f"görevi bulunamayan metinler: {missing}")
    for item in items:
        print(
            f"{item.id}: {item.task_id}, {count_words(item.text)} Wörter, beklenen {item.expected_score}"
        )

    reports = [
        run_model(m, items, tasks, args.repeats, args.pause) for m in args.models.split(",") if m
    ]
    print()
    print(markdown(reports))
    if args.json:
        Path(args.json).write_text(
            json.dumps(
                [{"model": r.model, "runs": [vars(x) for x in r.runs]} for r in reports], indent=2
            ),
            encoding="utf-8",
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
