from dataclasses import dataclass
from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from redis.exceptions import RedisError
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.pull_requests import validate_pull_request_url
from app.github import PullRequestRef
from app.models import Review
from app.reviews import PendingLimitReached, find_review, submit_review

router = APIRouter(prefix="/reviews")
GUEST_COOKIE = "reviewpilot_guest"
REQUESTS_PER_MINUTE = 60


@dataclass(frozen=True)
class ReviewResponse:
    id: UUID
    owner: str
    repository: str
    pr_number: int
    status: str
    created_at: datetime
    expires_at: datetime

    @classmethod
    def from_review(cls, review: Review) -> "ReviewResponse":
        return cls(
            id=review.id,
            owner=review.owner,
            repository=review.repository,
            pr_number=review.pull_number,
            status=review.status,
            created_at=review.created_at,
            expires_at=review.expires_at,
        )


def check_submission_rate(request: Request) -> None:
    # Use the API peer, never a caller-supplied forwarding header. Traffic
    # through the Next.js proxy shares this coarse limit.
    peer = request.client.host if request.client else "unknown"
    key = f"reviewpilot:submissions:{peer}"
    with request.app.state.redis.pipeline() as pipe:
        pipe.incr(key)
        pipe.expire(key, 60, nx=True)
        pipe.ttl(key)
        count, _, ttl = pipe.execute()
    if count > REQUESTS_PER_MINUTE:
        raise HTTPException(
            429, "Too many submissions.", headers={"Retry-After": str(max(1, ttl))}
        )


@router.post(
    "",
    status_code=201,
    responses={
        200: {"model": ReviewResponse, "description": "Existing pending review"},
        429: {"description": "Submission limit reached"},
        503: {"description": "Review submission unavailable"},
    },
)
def create_review(
    request: Request,
    response: Response,
    ref: Annotated[PullRequestRef, Depends(validate_pull_request_url)],
) -> ReviewResponse:
    """Save a pending review and job. No GitHub or AI calls are made."""
    try:
        check_submission_rate(request)
        with Session(request.app.state.database) as session, session.begin():
            review, token, created = submit_review(
                session, ref, request.cookies.get(GUEST_COOKIE)
            )
            result = ReviewResponse.from_review(review)
    except PendingLimitReached:
        raise HTTPException(429, "Too many pending reviews for this guest.") from None
    except (SQLAlchemyError, RedisError):
        raise HTTPException(503, "Review submission unavailable.") from None

    if not created:
        response.status_code = 200
    response.headers["Location"] = request.app.url_path_for(
        "get_review", review_id=result.id
    )
    response.headers["Cache-Control"] = "private, no-store"
    response.set_cookie(
        GUEST_COOKIE,
        token,
        max_age=86400,
        path=request.url.path,
        httponly=True,
        secure=request.url.scheme == "https",
        samesite="lax",
    )
    return result


@router.get(
    "/{review_id}",
    responses={
        404: {"description": "Review unavailable to this guest"},
        503: {"description": "Review storage unavailable"},
    },
)
def get_review(review_id: UUID, request: Request, response: Response) -> ReviewResponse:
    """Read a review using the guest cookie issued on submission."""
    headers = {"Cache-Control": "private, no-store"}
    token = request.cookies.get(GUEST_COOKIE)
    if token:
        try:
            with Session(request.app.state.database) as session:
                review = find_review(session, review_id, token)
                if review is not None:
                    response.headers.update(headers)
                    return ReviewResponse.from_review(review)
        except SQLAlchemyError:
            raise HTTPException(503, "Review storage unavailable.") from None
    raise HTTPException(404, "Review not found.", headers=headers)
