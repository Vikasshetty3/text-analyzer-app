import os
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

# Ensure tests never touch production/local Postgres
os.environ.setdefault("JWT_SECRET_KEY", "pytest-jwt-secret-key-at-least-32-chars")

from app.core.database import Base, get_db
from app.core.rate_limit import limiter
from app.main import app
from app.routers.submissions import get_gemini_service
from app.services.gemini import GeminiAnalyzerService


class FakeGeminiService(GeminiAnalyzerService):
    """Deterministic Gemini stub for offline unit and integration tests."""

    def __init__(self, responses: list[str] | None = None) -> None:
        self.api_key = "fake-key"
        self.model = "gemini-1.5-flash"
        self.calls: int = 0
        self._responses = responses or [
            (
                "Themes across the ten passages emphasize adaptability, structured planning, "
                "and community resilience. The overall tone is analytical, constructive, and "
                "pragmatic. Key takeaways highlight combining intentional systems with transparent "
                "communication and preventative maintenance to sustain long-term performance."
            )
        ]

    def _call_gemini(self, prompt: str) -> str:
        idx = min(self.calls, len(self._responses) - 1)
        self.calls += 1
        return self._responses[idx]


@pytest.fixture()
def db_session(tmp_path) -> Generator[Session, None, None]:
    db_file = tmp_path / "test_suite.db"
    engine = create_engine(
        f"sqlite:///{db_file}",
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture()
def fake_gemini() -> FakeGeminiService:
    return FakeGeminiService()


@pytest.fixture()
def client(db_session: Session, fake_gemini: FakeGeminiService) -> Generator[TestClient, None, None]:
    def _override_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = _override_db
    app.dependency_overrides[get_gemini_service] = lambda: fake_gemini
    limiter.reset()

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    limiter.reset()
