"""LLM süre ölçümü (P04-T09): gerçek yazma değerlendirmesini N kez çalıştırır.

    docker compose exec api python -m app.ai.benchmark            # 20 istek, ex-sch2
    docker compose exec api python -m app.ai.benchmark --n 5 --pause 2
    docker compose exec api python -m app.ai.benchmark --chain groq,groq_alt,openrouter

Worker'ın yaptığı işin aynısı (ön kontrol → LanguageTool → LLM → birleştirme), yalnızca kuyruk ve
veritabanı yok. Önbellek KAPALI: her istek gerçekten sağlayıcıya gider (ücretsiz kota harcar).
Metin ~350 kelime, özgün (kasıtlı birkaç hata içerir). Hiçbir şey kaydedilmez.
"""

from __future__ import annotations

import argparse
import statistics
import time
from collections import Counter
from pathlib import Path

from app.ai.llm_gateway import LLMGateway, LLMUnavailableError, load_providers
from app.content.loader import load_content
from app.core.config import get_settings
from app.submissions.queue import JobError
from app.submissions.writing_pipeline import evaluate_writing

LIMIT_SECONDS = 60.0

TEXT = """\
Immer mehr Studierende in Deutschland arbeiten neben ihrem Studium. Die Grafik zeigt, dass der
Anteil der Studierenden mit einem Nebenjob in den letzten Jahren deutlich gestiegen ist. Im Jahr
2014 hatten ungefähr 58 Prozent einen Job, im Jahr 2026 waren es schon fast 70 Prozent. Besonders
in großen Städten ist diese Entwicklung stark zu sehen, weil dort die Mieten sehr hoch sind.

Für diese Entwicklung gibt es mehrere Gründe. Der wichtigste Grund ist das Geld. Viele Studierende
bekommen von ihren Eltern nicht genug Unterstützung, und das BAföG reicht oft nicht für Miete,
Essen und Bücher. Ein zweiter Grund ist die Berufserfahrung. Wer schon während dem Studium in einem
Unternehmen arbeitet, kann wichtige Kontakte knüpfen und später leichter eine feste Stelle finden.
Außerdem möchten manche Studierende einfach unabhängig sein und sich etwas Besonderes leisten,
zum Beispiel eine Reise oder ein neues Laptop.

Allerdings hat ein Nebenjob auch Nachteile. Wenn man mehr als zwanzig Stunden pro Woche arbeitet,
bleibt wenig Zeit für Vorlesungen, Seminare und das Lernen zu Hause. Viele Studierende sind deshalb
müde und gestresst, und manche brauchen länger für ihr Studium. Es kann auch passieren, dass die
Noten schlechter werden, weil man sich nicht richtig auf die Prüfungen vorbereiten kann.

In meinem Heimatland ist die Situation etwas anders. Dort wohnen die meisten Studierenden bei ihren
Eltern, deshalb müssen sie keine Miete bezahlen. Nebenjobs sind zwar auch verbreitet, aber sie sind
meistens kürzer und finden oft nur in den Semesterferien statt. Außerdem gibt es weniger Stellen
für Studierende, weil viele Firmen lieber Vollzeitkräfte einstellen.

Meiner Meinung nach ist ein Nebenjob sinnvoll, wenn er nicht zu viel Zeit kostet und etwas mit dem
Studienfach zu tun hat. Eine Stelle als Hilfskraft an der Universität ist zum Beispiel ideal, denn
man verdient Geld und lernt gleichzeitig etwas für die Zukunft. Ein Job ohne Bezug zum Studium kann
dagegen schnell zur Belastung werden. Die Hochschulen sollten deshalb mehr flexible Stellen anbieten,
und der Staat sollte das BAföG erhöhen, damit niemand wegen Geldmangel sein Studium abbrechen muss.
Nur so können alle Studierenden ihr Studium erfolgreich und in angemessener Zeit abschließen.
"""


def run(n: int, task_id: str, pause: float, chain: str | None = None, log=print) -> list[dict]:
    settings = get_settings()
    if chain:
        settings = settings.model_copy(update={"llm_provider_chain": chain})
    bundle = load_content(Path(settings.content_dir), include_examples=True)
    task = bundle.tasks[task_id]
    gw = LLMGateway(load_providers(settings), settings=settings, cache=None)  # önbellek kapalı
    log(
        f"Aufgabe {task_id}, Text {len(TEXT.split())} Wörter, {n} Anfragen, Cache aus, "
        f"Kette {settings.llm_provider_chain}"
    )
    results: list[dict] = []
    try:
        for i in range(1, n + 1):
            started = time.monotonic()
            row: dict = {"i": i}
            try:
                fb = evaluate_writing(task, TEXT, llm=gw.complete_json)
                row.update(ok=True, score=fb.score, provider=fb.provider, model=fb.model)
            except (JobError, LLMUnavailableError) as exc:
                row.update(ok=False, error=getattr(exc, "code", "LLM_UNAVAILABLE"))
            row["seconds"] = round(time.monotonic() - started, 1)
            results.append(row)
            what = (
                f"Punktzahl {row['score']}, {row['provider']}/{row['model']}"
                if row["ok"]
                else f"FEHLER {row['error']}"
            )
            log(f"{i:2d}. {row['seconds']:5.1f} s  {what}")
            if pause and i < n:
                time.sleep(pause)
    finally:
        gw.close()
    return results


def summary(results: list[dict]) -> str:
    secs = sorted(r["seconds"] for r in results)
    in_time = sum(1 for r in results if r["ok"] and r["seconds"] <= LIMIT_SECONDS)
    providers = Counter(r["provider"] for r in results if r["ok"])
    p90 = secs[max(0, round(0.9 * len(secs)) - 1)]
    return (
        f"Ergebnis: {in_time}/{len(results)} erfolgreich in ≤ {LIMIT_SECONDS:.0f} s · "
        f"Median {statistics.median(secs):.1f} s · p90 {p90:.1f} s · max {secs[-1]:.1f} s · "
        f"Anbieter {dict(providers)} · Fehler {sum(1 for r in results if not r['ok'])}"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="LLM-Laufzeitmessung (P04-T09)")
    parser.add_argument("--n", type=int, default=20)
    parser.add_argument("--task", default="ex-sch2")
    parser.add_argument("--pause", type=float, default=0.0, help="Pause zwischen Anfragen (s)")
    parser.add_argument("--chain", default=None, help="LLM_PROVIDER_CHAIN nur für diese Messung")
    args = parser.parse_args(argv)
    results = run(args.n, args.task, args.pause, args.chain)
    print(summary(results))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
