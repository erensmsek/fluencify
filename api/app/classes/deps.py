"""Öğretmen uç noktaları için erişim kontrolü (P08-T01)."""

from app.auth.deps import require_role
from app.auth.models import Role

# Öğretmen uç noktalarına yalnızca Lehrkraft (ve yönetici) erişir; öğrenci 403 alır.
LEHRKRAFT_ROLES = (Role.LEHRKRAFT, Role.ADMIN)
require_lehrkraft = require_role(*LEHRKRAFT_ROLES)
