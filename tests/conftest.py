import os
from collections.abc import Generator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, delete, inspect, text
from sqlalchemy.orm import Session, sessionmaker

os.environ.setdefault("DATABASE_URL", os.getenv("TEST_DATABASE_URL", "sqlite:///./test.db"))
os.environ.setdefault("ADMIN_API_KEY", "test-admin-key")

from app.db.base import Base
from app.db.session import get_db_session
from app.main import app
from app.models.audit_log import AuditLog
from app.models.feature_flag import FeatureFlag
from app.models.project import Project

TEST_DB_URL = os.environ["DATABASE_URL"]
engine = create_engine(TEST_DB_URL, future=True)
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def _alembic_config() -> Config:
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    config.set_main_option("sqlalchemy.url", TEST_DB_URL)
    return config


@pytest.fixture(scope="session", autouse=True)
def migrated_database() -> Generator[None, None, None]:
    alembic_config = _alembic_config()
    inspector = inspect(engine)
    if inspector.get_table_names():
        if engine.dialect.name == "postgresql":
            with engine.begin() as connection:
                connection.execute(text("DROP SCHEMA public CASCADE"))
                connection.execute(text("CREATE SCHEMA public"))
                connection.commit()
        else:
            Base.metadata.drop_all(bind=engine)
    command.upgrade(alembic_config, "head")
    yield
    with engine.begin() as connection:
        if engine.dialect.name == "postgresql":
            connection.execute(text("DROP SCHEMA public CASCADE"))
            connection.execute(text("CREATE SCHEMA public"))
        else:
            AuditLog.__table__.drop(connection, checkfirst=True)
            FeatureFlag.__table__.drop(connection, checkfirst=True)
            Project.__table__.drop(connection, checkfirst=True)


@pytest.fixture(autouse=True)
def clean_database(migrated_database: None) -> Generator[None, None, None]:
    with TestingSessionLocal() as session:
        session.execute(delete(AuditLog))
        session.execute(delete(FeatureFlag))
        session.execute(delete(Project))
        session.commit()
    yield


@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def override_get_db_session() -> Generator[Session, None, None]:
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db_session] = override_get_db_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def admin_headers() -> dict[str, str]:
    return {"X-API-Key": os.environ["ADMIN_API_KEY"]}
