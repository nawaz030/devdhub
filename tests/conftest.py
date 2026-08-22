import os
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+psycopg2://devops_user:root@db:5432/devops_command_hub_test",
)

from app.main import app          # noqa: E402  (import after env var is set)
from app.database import Base, engine, get_db


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)

    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT tgname
            FROM pg_trigger
            WHERE tgrelid = 'commands'::regclass
            AND NOT tgisinternal;
        """))

        print("\nTriggers on commands:")
        for row in result:
            print(row[0])

    yield

    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db_session():
    """One transaction per test, rolled back afterward so tests don't leak state into each other."""
    connection = engine.connect()
    transaction = connection.begin()
    TestingSessionLocal = sessionmaker(bind=connection)
    session = TestingSessionLocal()

    def override_get_db():
        try:
            yield session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    yield session

    session.close()
    transaction.rollback()
    connection.close()
    app.dependency_overrides.clear()


@pytest.fixture()
def client(db_session):
    return TestClient(app)


@pytest.fixture()
def seeded_command(db_session):
    """Inserts one service/category/command directly, for tests that need existing data."""
    from app import models

    service = models.Service(slug="linux", name="Linux")
    db_session.add(service)
    db_session.flush()

    category = models.Category(service_id=service.id, slug="permissions", name="Permissions")
    db_session.add(category)
    db_session.flush()

    command = models.Command(
        category_id=category.id,
        command="chmod 755 script.sh",
        short_description="Change file permissions",
        explanation="Sets read/write/execute permissions using octal notation.",
        example="chmod 755 deploy.sh",
        tags="permissions,chmod",
    )
    db_session.add(command)
    db_session.commit()
    db_session.refresh(command)
    return command