import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import main
from app.models import Base
from app.rate_limit import RateLimiter


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
    TestSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestSession()
        try:
            yield db
        finally:
            db.close()

    main.app.dependency_overrides[main.get_db] = override_get_db

    # Give each test its own rate-limiter state so tests don't bleed into each other.
    monkeypatch.setattr(main, "report_limiter", RateLimiter(max_requests=5, window_seconds=60))
    monkeypatch.setattr(main, "check_limiter", RateLimiter(max_requests=30, window_seconds=60))

    with TestClient(main.app) as test_client:
        yield test_client

    main.app.dependency_overrides.clear()
