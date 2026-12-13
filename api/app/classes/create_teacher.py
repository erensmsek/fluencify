"""Öğretmen hesabı açar veya mevcut hesabı öğretmen yapar (P08-T01).

Herkes kendini öğretmen olarak kaydedemez: kayıt formu her zaman "lernende" hesabı açar.
Öğretmen hesabını yalnızca sunucuya erişimi olan kişi bu betikle açar.

Kullanım (Docker):

    docker compose exec api python -m app.classes.create_teacher --email frau.weber@example.de --name "Frau Weber"

- Hesap yoksa açılır; şifre ekrana yazdırılmadan sorulur. Etkileşimsiz kullanım için şifre
  bir ortam değişkeninden okunabilir: --password-env LEHRKRAFT_PASSWORD
- Hesap varsa yalnızca rolü "lehrkraft" yapılır (şifre değişmez).
- --demote: öğretmen rolünü geri alır ("lernende").
"""

from __future__ import annotations

import argparse
import getpass
import os
import sys

from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.auth.models import Role, User
from app.auth.schemas import RegisterIn
from app.auth.service import get_user_by_email, register
from app.core.db import SessionLocal


class TeacherError(Exception):
    """Kullanıcıya gösterilecek hata."""


def _first_error(e: ValidationError) -> str:
    err = e.errors()[0]
    return f"{'.'.join(str(p) for p in err['loc'])}: {err['msg']}"


def ensure_teacher(
    db: Session, email: str, name: str | None, password: str | None
) -> tuple[User, str]:
    """Öğretmen hesabını hazırlar. Dönüş: (kullanıcı, "angelegt" | "befoerdert" | "unveraendert")."""
    email = email.strip().lower()
    user = get_user_by_email(db, email)
    if user is None:
        if not name:
            raise TeacherError("Neues Konto: --name ist erforderlich.")
        if not password:
            raise TeacherError("Neues Konto: Passwort fehlt.")
        try:
            data = RegisterIn(email=email, password=password, display_name=name)
        except ValidationError as e:
            raise TeacherError(_first_error(e)) from e
        user = register(db, data.email, data.password, data.display_name)
        status = "angelegt"
    elif user.role in (Role.LEHRKRAFT, Role.ADMIN):
        return user, "unveraendert"
    else:
        status = "befoerdert"
    user.role = Role.LEHRKRAFT
    db.commit()
    db.refresh(user)
    return user, status


def demote_teacher(db: Session, email: str) -> User:
    user = get_user_by_email(db, email.strip().lower())
    if user is None:
        raise TeacherError("Kein Konto mit dieser E-Mail-Adresse.")
    if user.role == Role.ADMIN:
        raise TeacherError("Administratorkonten werden hier nicht geändert.")
    user.role = Role.LERNENDE
    db.commit()
    db.refresh(user)
    return user


def _read_password(env_name: str | None) -> str:
    if env_name:
        value = os.environ.get(env_name, "")
        if not value:
            raise TeacherError(f"Umgebungsvariable {env_name} ist leer.")
        return value
    if not sys.stdin.isatty():
        raise TeacherError("Kein Terminal für die Passworteingabe: --password-env verwenden.")
    first = getpass.getpass("Passwort (mind. 8 Zeichen): ")
    if first != getpass.getpass("Passwort wiederholen: "):
        raise TeacherError("Die Passwörter stimmen nicht überein.")
    return first


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Lehrkraft-Konto anlegen oder Rolle vergeben (P08-T01)"
    )
    ap.add_argument("--email", required=True)
    ap.add_argument("--name", help="Anzeigename (nur für neue Konten)")
    ap.add_argument("--password-env", help="Passwort aus dieser Umgebungsvariable lesen")
    ap.add_argument("--demote", action="store_true", help="Lehrkraft-Rolle entziehen")
    args = ap.parse_args(argv)

    db = SessionLocal()
    try:
        if args.demote:
            user = demote_teacher(db, args.email)
            print(f"✓ {user.email}: Rolle jetzt '{user.role.value}'.")
            return 0
        exists = get_user_by_email(db, args.email.strip().lower()) is not None
        password = None if exists else _read_password(args.password_env)
        user, status = ensure_teacher(db, args.email, args.name, password)
        text = {
            "angelegt": "Lehrkraft-Konto angelegt",
            "befoerdert": "bestehendes Konto ist jetzt Lehrkraft",
            "unveraendert": "ist bereits Lehrkraft",
        }[status]
        print(f"✓ {user.email}: {text}.")
        return 0
    except TeacherError as e:
        print(f"✗ {e}", file=sys.stderr)
        return 1
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
