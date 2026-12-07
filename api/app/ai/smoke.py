"""Gerçek sağlayıcılarla duman testi (P04-T01).

Her sağlayıcıya ayrı ayrı kısa bir istek atar ve sağlayıcı, model, süre ve sonucu yazdırır.
Önbellek kullanılmaz; veritabanı gerekmez. Anahtarlar .env dosyasından okunur.

    python tools/llm_smoke.py                 # zincirdeki her sağlayıcıyı dener
    python tools/llm_smoke.py --chain         # gateway'i zincir olarak bir kez çağırır
    python tools/llm_smoke.py --list-models   # sağlayıcıların sunduğu model adlarını listeler

Docker ile: `docker compose exec api python -m app.ai.smoke`
CI'da ÇALIŞTIRILMAZ (gerçek API çağırır).
"""

import argparse
import sys

import httpx
from pydantic import BaseModel, Field

from app.ai.llm_gateway import LLMGateway, LLMUnavailableError, load_providers
from app.core.config import get_settings


class SmokeAnswer(BaseModel):
    korrigiert: str = Field(description="Der korrigierte Satz")
    fehler_anzahl: int = Field(ge=0, le=10)


MESSAGES = [
    {
        "role": "system",
        "content": "Du bist ein Deutschlehrer. Antworte knapp.",
    },
    {
        "role": "user",
        "content": "Korrigiere den Satz und zähle die Fehler: 'Ich habe gestern nach Berlin gefahren.'",
    },
]


def _list_models(providers) -> None:
    with httpx.Client(timeout=30) as client:
        for p in providers:
            headers = {"Authorization": f"Bearer {p.api_key}"} if p.api_key else {}
            try:
                url = f"{p.base_url}/models"
                if p.name == "cloudflare":  # Cloudflare'in OpenAI uyumlu /models ucu yok
                    root = p.base_url.removesuffix("/v1")
                    url = f"{root}/models/search?task=Text%20Generation&per_page=200"
                resp = client.get(url, headers=headers)
                resp.raise_for_status()
                data = resp.json()
                items = data.get("data") or data.get("result") or data.get("models") or []
                key = "name" if p.name == "cloudflare" else "id"
                ids = sorted(str(m.get(key) or m.get("name")) for m in items)
                if p.name == "openrouter":
                    ids = [i for i in ids if i.endswith(":free")]
                print(f"\n== {p.name} ({len(ids)} Modelle) ==")
                for i in ids:
                    print("  ", i)
            except Exception as exc:  # araç yalnızca rapor eder
                print(f"\n== {p.name}: FEHLER {exc}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--chain", action="store_true", help="Zinciri bir kez çağır")
    parser.add_argument("--list-models", action="store_true", help="Model adlarını listele")
    args = parser.parse_args(argv)

    settings = get_settings()
    providers = load_providers(settings)
    if not providers:
        print("Kein Anbieter konfiguriert. API-Schlüssel in .env eintragen (siehe .env.example).")
        return 1
    print("Zincir:", " → ".join(f"{p.name}({p.model})" for p in providers))

    if args.list_models:
        _list_models(providers)
        return 0

    groups = [providers] if args.chain else [[p] for p in providers]
    failed = 0
    for group in groups:
        gw = LLMGateway(group, settings=settings, cache=None)
        try:
            r = gw.complete_json(MESSAGES, SmokeAnswer, task_kind="smoke")
            print(
                f"OK    {r.provider:<11} {r.model:<45} {r.latency_ms:>6} ms  "
                f"tokens={(r.usage or {}).get('total_tokens')}  → {r.data}"
            )
        except LLMUnavailableError as exc:
            failed += 1
            print(f"FEHLER {group[0].name:<11} {'; '.join(exc.failures)}")
        finally:
            gw.close()
    return 1 if failed == len(groups) else 0


if __name__ == "__main__":
    sys.exit(main())
