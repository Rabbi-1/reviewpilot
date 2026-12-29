from collections.abc import Iterator
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client() -> Iterator[TestClient]:
    # Isolate each test's short-lived Redis submission counter.
    with TestClient(app, client=(f"test-{uuid4().hex}", 50000)) as test_client:
        yield test_client
