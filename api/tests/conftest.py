"""Tests run against a real PostgreSQL database, migrated with Alembic.

Using real Postgres (not SQLite) means the enum type, constraints and migrations are all
exercised exactly as they run in production.
"""

import os
from collections.abc import Iterator

os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+psycopg://jobtracker:jobtracker@localhost:5432/jobtracker_test",
)
os.environ["ENVIRONMENT"] = "test"
os.environ["AUTH_MODE"] = "dev"

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.db import get_engine
from app.main import create_app


@pytest.fixture(scope="session", autouse=True)
def migrated_db() -> Iterator[None]:
    cfg = Config(os.path.join(os.path.dirname(__file__), "..", "alembic.ini"))
    command.downgrade(cfg, "base")
    command.upgrade(cfg, "head")
    yield


@pytest.fixture(autouse=True)
def clean_tables() -> Iterator[None]:
    yield
    with get_engine().begin() as conn:
        conn.execute(text("TRUNCATE users, companies, applications, status_events CASCADE"))


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(create_app()) as c:
        yield c
