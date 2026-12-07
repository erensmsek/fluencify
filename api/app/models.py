"""Tüm ORM modellerini tek yerde içe aktarır (Alembic autogenerate ve testler için).

Yeni bir modül model eklediğinde buraya da eklenmelidir.
"""

from app.auth.models import User  # noqa: F401
from app.core.db import Base  # noqa: F401
