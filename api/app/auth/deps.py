import uuid
from collections.abc import Callable

import jwt
from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.auth.models import Role, User
from app.core.config import get_settings
from app.core.db import get_db
from app.core.errors import AppError
from app.core.security import decode_access_token


def _not_authenticated() -> AppError:
    return AppError(401, "NOT_AUTHENTICATED", "Bitte melden Sie sich an.")


def _token_from_request(request: Request) -> str | None:
    token = request.cookies.get(get_settings().cookie_name)
    if token:
        return token
    # Swagger UI ve araçlar için "Authorization: Bearer <token>" da kabul edilir.
    auth = request.headers.get("Authorization", "")
    if auth.lower().startswith("bearer "):
        return auth[7:].strip() or None
    return None


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    token = _token_from_request(request)
    if not token:
        raise _not_authenticated()
    try:
        payload = decode_access_token(token)
    except jwt.ExpiredSignatureError as exc:
        raise AppError(
            401, "TOKEN_EXPIRED", "Ihre Sitzung ist abgelaufen. Bitte melden Sie sich erneut an."
        ) from exc
    except jwt.PyJWTError as exc:
        raise _not_authenticated() from exc

    try:
        user_id = uuid.UUID(payload["sub"])
    except (KeyError, ValueError) as exc:
        raise _not_authenticated() from exc

    user = db.get(User, user_id)
    if user is None:
        raise _not_authenticated()
    return user


def require_role(*roles: Role) -> Callable[..., User]:
    """Yalnızca belirtilen rollere izin veren bağımlılık üretir."""

    def dependency(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise AppError(403, "FORBIDDEN", "Dafür haben Sie keine Berechtigung.")
        return user

    return dependency
