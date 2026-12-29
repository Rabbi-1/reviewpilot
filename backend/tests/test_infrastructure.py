import os
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models import Review

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_INTEGRATION_TESTS") != "1",
    reason="requires PostgreSQL with migrations applied and Redis",
)


def test_store_connectivity_and_review_schema() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/ready")
        assert response.status_code == 200
        assert response.json() == {"postgres": "ok", "redis": "ok"}

        # Closing the session rolls back this test row, including on failure.
        with Session(app.state.database) as session:
            review = Review(
                owner="example", repository="demo", pull_number=1, guest_hash="test"
            )
            session.add(review)
            session.flush()
            session.refresh(review)
            assert isinstance(review.id, UUID)
            assert review.created_at.tzinfo is not None
            assert review.pull_number == 1
