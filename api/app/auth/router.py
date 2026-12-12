from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.auth import service
from app.auth.deps import get_current_user
from app.auth.models import User
from app.auth.schemas import LoginIn, ProfileUpdate, RegisterIn, UserOut
from app.core.config import get_settings
from app.core.db import get_db
from app.core.security import create_access_token

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _set_auth_cookie(response: Response, user: User) -> None:
    settings = get_settings()
    response.set_cookie(
        key=settings.cookie_name,
        value=create_access_token(str(user.id), user.role.value),
        max_age=settings.jwt_ttl_minutes * 60,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        path="/",
    )


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(data: RegisterIn, response: Response, db: Session = Depends(get_db)) -> User:
    user = service.register(db, data.email, data.password, data.display_name)
    _set_auth_cookie(response, user)  # kayıttan sonra otomatik giriş
    return user


@router.post("/login", response_model=UserOut)
def login(data: LoginIn, response: Response, db: Session = Depends(get_db)) -> User:
    user = service.authenticate(db, data.email, data.password)
    _set_auth_cookie(response, user)
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response) -> Response:
    response.delete_cookie(get_settings().cookie_name, path="/")
    response.status_code = status.HTTP_204_NO_CONTENT
    return response


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)) -> User:
    return user


@router.patch("/me", response_model=UserOut)
def update_me(
    data: ProfileUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> User:
    """Profil ve hedefler (P06-T07). Gönderilmeyen alanlar değişmez."""
    for field in data.model_fields_set:
        setattr(user, field, getattr(data, field))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
