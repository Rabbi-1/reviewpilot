from collections.abc import Iterator
from unittest.mock import MagicMock, Mock

import pytest
from fastapi.testclient import TestClient
from redis import Redis
from redis.exceptions import ConnectionError as RedisConnectionError
from sqlalchemy import Engine
from sqlalchemy.exc import OperationalError

from app.main import app


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client


def test_health_reports_ok(client: TestClient) -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_rejects_post(client: TestClient) -> None:
    response = client.post("/api/v1/health")

    assert response.status_code == 405


def test_health_requires_api_version(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 404


@pytest.mark.parametrize(
    ("postgres_ok", "redis_ok"),
    [(True, True), (False, True), (True, False), (False, False)],
)
def test_readiness_checks_both_stores(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    postgres_ok: bool,
    redis_ok: bool,
) -> None:
    database = MagicMock(spec=Engine)
    database.connect.return_value.__enter__.return_value.scalar.return_value = 1
    redis = Mock(spec=Redis)
    redis.ping.return_value = True
    if not postgres_ok:
        database.connect.side_effect = OperationalError(None, None, OSError("private"))
    if not redis_ok:
        redis.ping.side_effect = RedisConnectionError("private")
    monkeypatch.setattr(app.state, "database", database)
    monkeypatch.setattr(app.state, "redis", redis)

    assert client.get("/api/v1/health").status_code == 200
    database.connect.assert_not_called()
    redis.ping.assert_not_called()

    response = client.get("/api/v1/ready")

    assert response.status_code == (200 if postgres_ok and redis_ok else 503)
    assert response.json() == {
        "postgres": "ok" if postgres_ok else "unavailable",
        "redis": "ok" if redis_ok else "unavailable",
    }
    database.connect.assert_called_once()
    redis.ping.assert_called_once()
