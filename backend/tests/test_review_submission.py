import os
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from uuid import UUID, uuid4

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import Connection, create_engine, event, func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from sqlalchemy.schema import CreateSchema, DropSchema

from app.api import reviews
from app.config import database_url
from app.main import app
from app.models import Review, ReviewJob

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_INTEGRATION_TESTS") != "1",
    reason="requires PostgreSQL with migrations applied and Redis",
)

REVIEWS = "/api/v1/reviews"


@pytest.fixture(scope="module", autouse=True)
def submission_schema() -> Iterator[None]:
    # Real commits, concurrent connections and expiry cleanup must all stay
    # separate from the developer's reviews. Migrate an empty schema for this run.
    schema = f"submission_test_{uuid4().hex}"
    engine = create_engine(database_url())
    with engine.begin() as connection:
        connection.execute(CreateSchema(schema))
    try:
        with pytest.MonkeyPatch.context() as patch:
            patch.setenv("PGOPTIONS", f"-csearch_path={schema}")
            command.upgrade(Config("alembic.ini"), "head")
            yield
    finally:
        with engine.begin() as connection:
            connection.execute(DropSchema(schema, cascade=True))
        engine.dispose()


@pytest.fixture
def repository() -> str:
    return f"review-test-{uuid4().hex}"


def test_submit_and_repeat_pending_review(client: TestClient, repository: str) -> None:
    url = f"https://github.com/example/{repository}/pull/42"
    response = client.post(
        REVIEWS, json={"url": url}, headers={"Cookie": "reviewpilot_guest=untrusted"}
    )
    assert response.status_code == 201
    data = response.json()
    review_id = UUID(data["id"])
    assert response.headers["location"] == f"{REVIEWS}/{review_id}"
    cookie = response.headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=lax" in cookie
    assert "path=/api/v1/reviews" in cookie
    token = client.cookies["reviewpilot_guest"]
    assert token and token != "untrusted" and token not in response.text

    duplicate = client.post(
        REVIEWS,
        json={"url": f"https://github.com/Example/{repository.upper()}/pull/42"},
    )
    assert duplicate.status_code == 200
    assert duplicate.json() == data

    with Session(app.state.database) as session:
        review = session.scalars(
            select(Review).where(func.lower(Review.repository) == repository)
        ).one()
        assert review.id == review_id
        assert review.owner == data["owner"] == "example"
        assert review.repository == data["repository"] == repository
        assert review.pull_number == data["pr_number"] == 42
        assert review.status == data["status"] == "pending"
        assert review.created_at == datetime.fromisoformat(data["created_at"])
        assert review.expires_at == datetime.fromisoformat(data["expires_at"])
        assert review.expires_at - review.created_at == timedelta(hours=24)
        assert review.guest_hash and review.guest_hash != token
        assert review.guest_hash not in response.text
        job = session.get(ReviewJob, review_id)
        assert job is not None and job.dispatched_at is None


def test_reviews_are_private_to_each_guest(client: TestClient, repository: str) -> None:
    body = {"url": f"https://github.com/example/{repository}/pull/1"}
    first = client.post(REVIEWS, json=body)
    assert first.status_code == 201
    location = first.headers["location"]
    read = client.get(location)
    assert read.json() == first.json()
    assert "no-store" in read.headers["cache-control"]

    client.cookies.clear()
    assert client.get(location).status_code == 404
    second = client.post(REVIEWS, json=body)
    assert second.status_code == 201
    assert second.json()["id"] != first.json()["id"]
    assert client.get(location).status_code == 404
    assert client.get(second.headers["location"]).json() == second.json()


@pytest.mark.parametrize("clear_cookie", [False, True])
def test_expired_review_is_inaccessible_and_can_be_resubmitted(
    client: TestClient, repository: str, clear_cookie: bool
) -> None:
    body = {"url": f"https://github.com/example/{repository}/pull/2"}
    first = client.post(REVIEWS, json=body)
    assert first.status_code == 201
    with Session(app.state.database) as session, session.begin():
        review = session.get(Review, UUID(first.json()["id"]))
        assert review is not None
        review.expires_at = review.created_at - timedelta(hours=1)
        review.created_at -= timedelta(days=1)

    assert client.get(first.headers["location"]).status_code == 404
    if clear_cookie:
        client.cookies.clear()
    replacement = client.post(REVIEWS, json=body)
    assert replacement.status_code == 201
    assert replacement.json()["id"] != first.json()["id"]
    with Session(app.state.database) as session:
        expired_id = UUID(first.json()["id"])
        assert session.get(Review, expired_id) is None
        assert session.get(ReviewJob, expired_id) is None


def test_job_insert_failure_rolls_back_review(
    client: TestClient, repository: str
) -> None:
    def fail_insert(mapper: object, connection: Connection, job: ReviewJob) -> None:
        assert connection.scalar(select(Review.id).where(Review.id == job.review_id))
        raise SQLAlchemyError("private database error")

    event.listen(ReviewJob, "before_insert", fail_insert)
    try:
        body = {"url": f"https://github.com/example/{repository}/pull/3"}
        response = client.post(REVIEWS, json=body)
    finally:
        event.remove(ReviewJob, "before_insert", fail_insert)

    assert response.status_code == 503
    assert "private" not in response.text
    assert "set-cookie" not in response.headers
    with Session(app.state.database) as session:
        assert (
            session.scalar(select(Review).where(Review.repository == repository))
            is None
        )


def test_parallel_submissions_respect_duplicate_and_pending_limits(
    client: TestClient, repository: str
) -> None:
    def post(number: int) -> tuple[int, str | None]:
        body = {"url": f"https://github.com/example/{repository}/pull/{number}"}
        response = client.post(REVIEWS, json=body)
        return response.status_code, response.json().get("id")

    # Obtain a session before racing requests for the same guest.
    assert post(1)[0] == 201
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(post, [2, 2, 2, 2]))
        assert sorted(status for status, _ in results) == [200, 200, 200, 201]
        assert len({review_id for _, review_id in results}) == 1
        # Two different PRs compete for the final pending slot.
        assert sorted(status for status, _ in pool.map(post, [3, 4])) == [201, 429]
    assert post(2) == (200, results[0][1])


def test_rate_limit_survives_cookie_reset(
    client: TestClient, repository: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(reviews, "REQUESTS_PER_MINUTE", 1)
    body = {"url": f"https://github.com/example/{repository}/pull/5"}
    assert client.post(REVIEWS, json=body).status_code == 201
    client.cookies.clear()
    blocked = client.post(REVIEWS, json=body, headers={"X-Forwarded-For": "192.0.2.1"})
    assert blocked.status_code == 429
    assert 1 <= int(blocked.headers["retry-after"]) <= 60
    assert "set-cookie" not in blocked.headers
    with Session(app.state.database) as session:
        count = select(func.count(Review.id)).where(Review.repository == repository)
        assert session.scalar(count) == 1
