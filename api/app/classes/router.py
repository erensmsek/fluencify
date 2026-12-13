"""Öğretmen API'si: /api/lehrkraft/* (P08). Bütün uç noktalar Lehrkraft rolü ister."""

from fastapi import APIRouter, Depends

from app.auth.models import User
from app.classes.deps import require_lehrkraft
from app.classes.schemas import LehrkraftOut

router = APIRouter(prefix="/api/lehrkraft", tags=["lehrkraft"])


@router.get("/me", response_model=LehrkraftOut)
def lehrkraft_me(user: User = Depends(require_lehrkraft)) -> User:
    """Öğretmen görünümünün giriş noktası. Öğrenci 403 `FORBIDDEN` alır."""
    return user
