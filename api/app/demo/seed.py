"""Modül demo verileri (P24-T02/T03): her akış kendi modülünde `demo_data.seed_demo` yazar.

Sözleşme:
    # api/app/<modül>/demo_data.py
    def seed_demo(db: Session, users: DemoUsers) -> dict | int | None: ...

- `app.demo.reset` bütün `app.<paket>.demo_data` modüllerini bulur ve `seed_demo` varsa
  paket adı sırasıyla çağırır. `reset.py`'ye satır eklemek gerekmez (akışlar çakışmaz).
- Sabit tohum kullanın (`random.Random(<sabit>)`), zamanı `users.now`'dan hesaplayın:
  aynı komut her seferinde aynı demoyu kurar.
- LLM / STT çağrılmaz: yazma ve konuşma geri bildirimleri kayıtlı gelir (arayüzde yine
  "KI-Einschätzung").
- Bir modül hata verirse o modülün değişiklikleri geri alınır, hata yazılır, diğerleri devam eder.
"""

from __future__ import annotations

import importlib
import pkgutil
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy.orm import Session

import app
from app.auth.models import User


@dataclass(frozen=True)
class DemoUsers:
    lernende: User  # "Lena": boş hesap (ilk adımlar)
    fortgeschritten: User  # "Deniz": dolu hesap
    lehrkraft: User | None  # "Frau Weber"; DEMO_LEHRKRAFT_PASSWORD boşsa None
    now: datetime

    def get(self, rol: str, default: User | None = None) -> User | None:
        """Sözlük gibi de okunur (`users.get("fortgeschritten")`): bazı modüller (A6) böyle yazar."""
        value = (
            getattr(self, rol, default)
            if rol in ("lernende", "fortgeschritten", "lehrkraft")
            else default
        )
        return default if value is None else value


def seed_functions() -> list[tuple[str, Callable]]:
    """`app.<paket>.demo_data.seed_demo` fonksiyonları, paket adına göre sıralı."""
    found = []
    for info in sorted(pkgutil.iter_modules(app.__path__), key=lambda m: m.name):
        if not info.ispkg or info.name == "demo":
            continue
        name = f"app.{info.name}.demo_data"
        try:
            module = importlib.import_module(name)
        except ModuleNotFoundError as e:
            if e.name == name:
                continue
            raise
        fn = getattr(module, "seed_demo", None)
        if callable(fn):
            found.append((info.name, fn))
    return found


def seed_modules(db: Session, users: DemoUsers, log=print) -> dict[str, object]:
    results: dict[str, object] = {}
    for name, fn in seed_functions():
        try:
            results[name] = fn(db, users)
            db.commit()
        except Exception as e:  # noqa: BLE001 — bir modül demonun geri kalanını bozmasın
            db.rollback()
            results[name] = f"FEHLER: {e}"
            log(f"  Demo-Daten für '{name}' fehlgeschlagen: {e}")
    return results
