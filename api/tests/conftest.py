"""Test ortamı: ayrı `fluencify_test` veritabanı; her testten önce tablolar boşaltılır."""

import os

# Uygulama içe aktarılmadan ÖNCE veritabanı adresi test veritabanına çevrilir.
_test_url = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://fluencify:fluencify@localhost:5432/fluencify_test",
)
os.environ["DATABASE_URL"] = _test_url
os.environ["ALEMBIC_DATABASE_URL"] = _test_url

import pytest  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import text  # noqa: E402

from alembic import command  # noqa: E402
from app.core.db import SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402

API_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="session", autouse=True)
def _migrate():
    cfg = Config(os.path.join(API_DIR, "alembic.ini"))
    cfg.set_main_option("script_location", os.path.join(API_DIR, "alembic"))
    command.upgrade(cfg, "head")
    yield
    engine.dispose()


@pytest.fixture(autouse=True)
def _clean_tables():
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE users RESTART IDENTITY CASCADE"))
    yield


@pytest.fixture
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c
