"""
Shared pytest fixtures.

The schema is created from the SQLAlchemy models plus the analytical views in
etl/vistas_marts.py (not from Alembic), so the suite can run against an empty
PostgreSQL database, locally or in CI.
"""
import pytest
from sqlalchemy import text

import app.models.etl  # noqa: F401  (register models on Base.metadata)
import app.models.marts  # noqa: F401
from app.db.base import Base, SessionLocal, engine
from etl.init_catalog import init_catalog
from etl.vistas_marts import ALL_VIEWS


def _reset_schema():
    with engine.begin() as conn:
        conn.execute(text("DROP SCHEMA public CASCADE; CREATE SCHEMA public;"))


@pytest.fixture(scope="session", autouse=True)
def _schema():
    # The suite drops the whole public schema: never point it at a real database.
    if "test" not in (engine.url.database or ""):
        pytest.exit(
            f"Refusing to run tests against '{engine.url.database}'. "
            "Set DATABASE_URL to a database whose name contains 'test'.",
            returncode=2,
        )
    _reset_schema()
    Base.metadata.create_all(bind=engine)
    with engine.begin() as conn:
        for _name, view_sql in ALL_VIEWS:
            conn.execute(text(view_sql))
    session = SessionLocal()
    init_catalog(session)
    session.close()
    yield
    _reset_schema()


@pytest.fixture
def db():
    session = SessionLocal()
    yield session
    session.rollback()
    session.close()
