"""Shared test setup. pytest loads this file automatically.

Tests use their own database, named like yours plus "_test" (spliteasy_test),
so your development data is never touched. It is created if missing.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, make_url, text
from sqlalchemy.orm import sessionmaker

from app import models  # noqa: F401  (registers the tables on Base.metadata)
from app.config import settings
from app.database import Base, get_db
from app.main import app

dev_url = make_url(settings.database_url)
test_url = dev_url.set(database=f"{dev_url.database}_test")


# A fixture is reusable setup, like setUp() in PHPUnit. A test receives it by naming it
# as a parameter. Code after `yield` is the teardown. "session" scope runs it once.
@pytest.fixture(scope="session")
def engine():
    # CREATE DATABASE cannot run inside a transaction, hence AUTOCOMMIT.
    admin = create_engine(dev_url.set(database="postgres"), isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        exists = conn.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :name"), {"name": test_url.database}
        )
        if not exists:
            conn.execute(text(f'CREATE DATABASE "{test_url.database}"'))
    admin.dispose()

    test_engine = create_engine(test_url)
    yield test_engine
    test_engine.dispose()


@pytest.fixture
def client(engine):
    # Fresh tables for every test, like Laravel's RefreshDatabase.
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False)

    def get_test_db():
        with TestingSession() as db:
            yield db

    # Swap the real database dependency for the test one.
    app.dependency_overrides[get_db] = get_test_db
    # TestClient calls the app directly; no server needs to be running.
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
