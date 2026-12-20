from contextlib import contextmanager

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker


@pytest.fixture(scope="session")
def application(tmp_path_factory):
    path = tmp_path_factory.mktemp("bootstrap") / "bootstrap.db"

    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("DATABASE_URL", f"sqlite:///{path.as_posix()}")
        mp.setenv("JWT_SECRET", "test-only-secret-not-for-production-use")

        from main import app
        from database import engine

        yield app

        engine.dispose()


@pytest.fixture
def client_for_db(application):
    from main import create_app
    from database import get_db, enable_foreign_keys

    @contextmanager
    def open_client(db_path):
        engine = create_engine(
            f"sqlite:///{db_path.as_posix()}",
            connect_args={"check_same_thread": False}
        )

        event.listen(engine, "connect", enable_foreign_keys)

        TestingSessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=engine
        )

        test_app = create_app(engine)

        def override_get_db():
            db = TestingSessionLocal()
            try:
                yield db
            finally:
                db.close()

        test_app.dependency_overrides[get_db] = override_get_db

        try:
            with TestClient(test_app) as test_client:
                yield test_client
        finally:
            test_app.dependency_overrides.clear()
            engine.dispose()

    return open_client


@pytest.fixture
def client(client_for_db, tmp_path):
    with client_for_db(tmp_path / "test.db") as test_client:
        yield test_client