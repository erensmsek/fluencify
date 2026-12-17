"""Demo sıfırlama (P07-T02): tek komutla temiz demo durumu.

Kullanım (yalnızca DEMO_MODE=true iken, veritabanındaki HER ŞEYİ siler):
    docker compose exec api python -m app.demo.reset --yes

Adımlar:
1. Veritabanı şeması silinip yeniden kurulur (`alembic upgrade head`).
   Yapay zekâ önbelleği (`ai_cache`) korunur; P07-T01'deki ısıtılmış yanıtlar kaybolmaz.
   Önbelleği de silmek için `--clear-cache`.
2. İçerik yüklenir. Örnek görevler (`content/_examples`) yalnızca `CONTENT_INCLUDE_EXAMPLES=true`
   iken; demo verisi onlar yoksa gerçek görevleri kullanır (`app.demo.aufgaben`).
3. Demo hesapları oluşturulur (e-posta ve şifreler .env'den):
   - `DEMO_LERNENDE_*`: boş hesap (ilk giriş akışı için).
   - `DEMO_FORTGESCHRITTEN_*`: 30 günlük geçmiş, iki simülasyon, hedef TDN 4 ve sınav tarihi.
   - `DEMO_LEHRKRAFT_*` (P24): öğretmen "Frau Weber". Şifre boşsa atlanır (uyarı yazılır).
4. Modül demo verileri (P24): her `app/<modül>/demo_data.py` içindeki `seed_demo(db, users)`
   (bkz. `app/demo/seed.py`). Ör. sınıf + ödevler (P08), quiz + geçmiş oturum (P12).
"""

from __future__ import annotations

import argparse
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

from alembic.config import Config
from sqlalchemy import Engine, text

from alembic import command
from app.ai.cache import AiCacheRow
from app.auth import service as auth_service
from app.auth.models import User
from app.content.loader import load_content
from app.content.seed import seed_bundle
from app.core.config import Settings, get_settings
from app.core.db import SessionLocal, engine
from app.demo.seed import DemoUsers, seed_modules
from app.progress.demo_data import add_demo_data

API_DIR = Path(__file__).resolve().parents[2]
CACHE_COLUMNS_SQL = "SELECT * FROM ai_cache"
MIN_PASSWORD = 8
EXAM_IN_DAYS = 30


class DemoResetError(Exception):
    """Ayar eksik ya da DEMO_MODE kapalı: hiçbir şey değiştirilmedi."""


def check_settings(settings: Settings) -> None:
    if not settings.demo_mode:
        raise DemoResetError("Nur mit DEMO_MODE=true erlaubt (in .env).")
    missing = [
        name
        for name, value in (
            ("DEMO_LERNENDE_PASSWORD", settings.demo_lernende_password),
            ("DEMO_FORTGESCHRITTEN_PASSWORD", settings.demo_fortgeschritten_password),
        )
        if len(value) < MIN_PASSWORD
    ]
    if missing:
        raise DemoResetError(
            f"Bitte in .env setzen (mindestens {MIN_PASSWORD} Zeichen): {', '.join(missing)}"
        )


def _save_cache(eng: Engine) -> list[dict]:
    with eng.connect() as conn:
        exists = conn.scalar(text("SELECT to_regclass('public.ai_cache') IS NOT NULL"))
        if not exists:
            return []
        return [dict(r._mapping) for r in conn.execute(text(CACHE_COLUMNS_SQL))]


def _restore_cache(eng: Engine, rows: list[dict]) -> None:
    if not rows:
        return
    table = AiCacheRow.__table__
    known = set(table.columns.keys())
    with eng.begin() as conn:
        conn.execute(table.insert(), [{k: v for k, v in r.items() if k in known} for r in rows])


def reset_schema(eng: Engine, *, terminate_others: bool = True) -> None:
    """public şemasını siler ve migrasyonları baştan uygular."""
    with eng.begin() as conn:
        if terminate_others:
            # API ve worker'ın açık bağlantıları DROP'u bekletmesin (bağlantılar kendini yeniler).
            conn.execute(
                text(
                    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                    "WHERE datname = current_database() AND pid <> pg_backend_pid()"
                )
            )
        conn.execute(text("DROP SCHEMA public CASCADE"))
        conn.execute(text("CREATE SCHEMA public"))
    eng.dispose()
    cfg = Config(str(API_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(API_DIR / "alembic"))
    command.upgrade(cfg, "head")


def create_accounts(db, settings: Settings, now: datetime | None = None) -> tuple[User, User, int]:
    now = now or datetime.now(UTC)
    lernende = auth_service.register(
        db, settings.demo_lernende_email.strip().lower(), settings.demo_lernende_password, "Lena"
    )
    fort = auth_service.register(
        db,
        settings.demo_fortgeschritten_email.strip().lower(),
        settings.demo_fortgeschritten_password,
        "Deniz",
    )
    fort.target_tdn = 4
    fort.target_tdn_by_skill = {"schreiben": 5}
    fort.exam_date = (now + timedelta(days=EXAM_IN_DAYS)).date()
    fort.self_level = "B2"
    db.commit()
    results = add_demo_data(db, fort, now=now)
    return lernende, fort, results


def create_teacher(db, settings: Settings) -> User | None:
    """P24: öğretmen demo hesabı. Şifre ayarlı değilse None (öğretmen verisi atlanır)."""
    if len(settings.demo_lehrkraft_password) < MIN_PASSWORD:
        return None
    from app.classes.create_teacher import ensure_teacher  # döngüsel içe aktarmayı önler

    user, _ = ensure_teacher(
        db,
        settings.demo_lehrkraft_email.strip().lower(),
        "Frau Weber",
        settings.demo_lehrkraft_password,
    )
    return user


def run(
    *,
    settings: Settings | None = None,
    clear_cache: bool = False,
    terminate_others: bool = True,
    eng: Engine | None = None,
    log=print,
) -> dict:
    settings = settings or get_settings()
    eng = eng or engine
    check_settings(settings)
    started = time.monotonic()

    cache = [] if clear_cache else _save_cache(eng)
    log("1/4 Datenbank wird zurückgesetzt …")
    reset_schema(eng, terminate_others=terminate_others)
    _restore_cache(eng, cache)

    log("2/4 Inhalte werden geladen …")
    examples = settings.content_include_examples
    bundle = load_content(Path(settings.content_dir), include_examples=examples)
    for issue in bundle.errors:
        log(f"  Übersprungen: {issue}")
    with SessionLocal() as db:
        stats = seed_bundle(
            db, bundle, include_drafts=settings.content_include_drafts, include_examples=examples
        )

        log("3/4 Demo-Konten werden angelegt …")
        now = datetime.now(UTC)
        lernende, fort, results = create_accounts(db, settings, now=now)
        lehrkraft = create_teacher(db, settings)
        if lehrkraft is None:
            log(
                f"  Hinweis: DEMO_LEHRKRAFT_PASSWORD fehlt (mind. {MIN_PASSWORD} Zeichen) – "
                "Lehrkraft-Konto, Klasse und Live-Quiz werden übersprungen."
            )

        log("4/4 Demo-Daten der Module …")
        module_started = time.monotonic()
        modules = seed_modules(
            db,
            DemoUsers(lernende=lernende, fortgeschritten=fort, lehrkraft=lehrkraft, now=now),
            log=log,
        )
        summary = {
            "seconds": round(time.monotonic() - started, 1),
            "content": stats,
            "cache_rows_kept": len(cache),
            "lernende": lernende.email,
            "fortgeschritten": fort.email,
            "results": results,
            "lehrkraft": lehrkraft.email if lehrkraft else None,
            "module": modules,
            "module_seconds": round(time.monotonic() - module_started, 2),
        }
    if summary["lehrkraft"]:
        log(f"Lehrkraft: {summary['lehrkraft']}")
    for name, result in modules.items():
        if result is not None:
            log(f"  {name}: {result}")
    log(
        f"Fertig in {summary['seconds']} s. Konten: {summary['lernende']} (leer), "
        f"{summary['fortgeschritten']} ({results} Ergebnisse, 2 Simulationen). "
        f"KI-Cache behalten: {len(cache)} Einträge."
    )

    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Fluencify: Demo zurücksetzen (löscht ALLE Daten)")
    parser.add_argument("--yes", action="store_true", help="Löschen bestätigen")
    parser.add_argument("--clear-cache", action="store_true", help="auch den KI-Cache leeren")
    args = parser.parse_args(argv)
    try:
        check_settings(get_settings())
    except DemoResetError as e:
        print(e, file=sys.stderr)
        return 2
    if not args.yes:
        print("Löscht alle Konten und Ergebnisse. Zum Bestätigen: --yes", file=sys.stderr)
        return 2
    run(clear_cache=args.clear_cache)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
