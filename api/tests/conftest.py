"""Test ortamı: ayrı `fluencify_test` veritabanı; her testten önce tablolar boşaltılır."""

import os

# Uygulama içe aktarılmadan ÖNCE veritabanı adresi test veritabanına çevrilir.
_test_url = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://fluencify:fluencify@localhost:5432/fluencify_test",
)
os.environ["DATABASE_URL"] = _test_url
os.environ["ALEMBIC_DATABASE_URL"] = _test_url

API_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Repo'daki content/ klasörü (CI ve yerel); konteynerde bu yol /content olur.
CONTENT_ROOT = os.path.join(os.path.dirname(API_DIR), "content")
os.environ["CONTENT_DIR"] = CONTENT_ROOT
os.environ.setdefault("CONTENT_INCLUDE_EXAMPLES", "true")

import pytest  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import text  # noqa: E402

from alembic import command  # noqa: E402
from app.core.db import SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402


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
        conn.execute(
            text(
                "TRUNCATE users, tasks, exam_sets, strategy_cards, ai_cache RESTART IDENTITY CASCADE"
            )
        )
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


def load_example_bundle():
    """content/ klasörünü yükler, ama yalnızca _examples görevlerini bırakır.

    Testler gerçek içerikten (content/uebungen …, P21) bağımsız kalsın diye.
    """
    from pathlib import Path

    from app.content.loader import load_content

    bundle = load_content(Path(CONTENT_ROOT), include_examples=True)
    bundle.tasks = {k: v for k, v in bundle.tasks.items() if k in bundle.examples}
    return bundle


@pytest.fixture
def seeded(db):
    """content/_examples görevlerini test veritabanına yükler."""
    from app.content.seed import seed_bundle

    bundle = load_example_bundle()
    assert not bundle.errors, [str(i) for i in bundle.errors]
    seed_bundle(db, bundle, include_drafts=False, include_examples=True)
    return bundle


def login_as(client, email="lena@example.de", name="Lena"):
    res = client.post(
        "/api/auth/register",
        json={"email": email, "password": "geheim123", "display_name": name},
    )
    assert res.status_code == 201, res.text
    return res.json()


@pytest.fixture
def user_client(client, seeded):
    login_as(client)
    return client
