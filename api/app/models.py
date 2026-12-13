"""Tüm ORM modellerini tek yerde içe aktarır (Alembic autogenerate ve testler için).

Yeni bir modül model eklediğinde buraya da eklenmelidir.
"""

from app.ai.cache import AiCacheRow  # noqa: F401
from app.attempts.models import Attempt, ItemResponse  # noqa: F401
from app.auth.models import User  # noqa: F401
from app.content.models import ExamSetRow, StrategyCardRow, TaskRow  # noqa: F401
from app.core.db import Base  # noqa: F401
from app.erklaerungen.models import ErklaerungView  # noqa: F401
from app.exams.models import ExamSession  # noqa: F401
from app.placement.models import PlacementAnswer, PlacementAttempt  # noqa: F401
from app.submissions.models import (  # noqa: F401
    ErrorAnnotation,
    Feedback,
    FeedbackReport,
    SpeechMetricsRow,
    Submission,
)
