from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from redis.exceptions import RedisError
from sqlalchemy.exc import OperationalError

from app.main import app

REVIEWS = "/api/v1/reviews"
BODY = {"url": "https://github.com/Rabbi-1/reviewpilot/pull/10"}


@pytest.mark.parametrize(
    "body",
    [{}, {"url": 42}, {"url": "https://user:secret@github.com/a/b/pull/1"}],
)
def test_invalid_submission_does_not_contact_stores(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, body: dict[str, object]
) -> None:
    database, redis = MagicMock(), MagicMock()
    monkeypatch.setattr(app.state, "database", database)
    monkeypatch.setattr(app.state, "redis", redis)

    response = client.post(REVIEWS, json=body)
    assert response.status_code == 422
    assert "secret" not in response.text
    assert "set-cookie" not in response.headers
    redis.pipeline.assert_not_called()
    database.connect.assert_not_called()


def test_rate_limiter_failure_blocks_writes(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    database = MagicMock()
    monkeypatch.setattr(app.state, "database", database)
    monkeypatch.setattr(
        app.state.redis, "pipeline", MagicMock(side_effect=RedisError("secret"))
    )
    response = client.post(REVIEWS, json=BODY)
    assert response.status_code == 503
    assert "secret" not in response.text
    assert "set-cookie" not in response.headers
    database.connect.assert_not_called()


def test_get_without_session_skips_database_and_hides_storage_errors(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    connect = MagicMock(side_effect=OperationalError(None, None, OSError("secret")))
    monkeypatch.setattr(app.state.database, "connect", connect)
    path = f"{REVIEWS}/{uuid4()}"
    assert client.get(path).status_code == 404
    connect.assert_not_called()

    response = client.get(path, headers={"Cookie": "reviewpilot_guest=unknown"})
    assert response.status_code == 503
    assert "secret" not in response.text
