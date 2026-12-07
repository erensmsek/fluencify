from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.models import User
from app.core.config import get_settings
from app.core.errors import AppError
from app.core.security import hash_password, verify_password


def _invalid_credentials() -> AppError:
    return AppError(401, "INVALID_CREDENTIALS", "E-Mail oder Passwort ist falsch.")


def _locked_error() -> AppError:
    minutes = get_settings().login_lock_minutes
    return AppError(
        423,
        "ACCOUNT_LOCKED",
        f"Zu viele Fehlversuche. Bitte versuchen Sie es in {minutes} Minuten erneut.",
    )


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == email))


def register(db: Session, email: str, password: str, display_name: str) -> User:
    if get_user_by_email(db, email) is not None:
        raise AppError(409, "EMAIL_TAKEN", "Diese E-Mail-Adresse ist bereits registriert.")
    user = User(email=email, password_hash=hash_password(password), display_name=display_name)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate(db: Session, email: str, password: str, now: datetime | None = None) -> User:
    """Giriş bilgilerini kontrol eder. 5 hatalı denemede hesabı geçici olarak kilitler."""
    settings = get_settings()
    now = now or datetime.now(UTC)
    user = get_user_by_email(db, email)
    if user is None:
        raise _invalid_credentials()

    if user.is_locked(now):
        raise _locked_error()

    if not verify_password(password, user.password_hash):
        user.failed_logins += 1
        if user.failed_logins >= settings.login_max_failures:
            user.failed_logins = 0
            user.locked_until = now + timedelta(minutes=settings.login_lock_minutes)
            db.commit()
            raise _locked_error()
        db.commit()
        raise _invalid_credentials()

    user.failed_logins = 0
    user.locked_until = None
    db.commit()
    return user
