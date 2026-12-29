from collections.abc import Sequence
from hashlib import sha256
from secrets import token_urlsafe
from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.github import PullRequestRef
from app.models import Review, ReviewJob

MAX_PENDING_PER_GUEST = 3


class PendingLimitReached(Exception):
    """The guest already has the maximum number of pending reviews."""


def guest_hash(token: str) -> str:
    return sha256(token.encode()).hexdigest()


def _pending_for_guest(session: Session, token: str) -> Sequence[Review]:
    # Serialize the duplicate check and pending limit across API processes for
    # this guest. PostgreSQL releases the lock on commit or rollback.
    digest = guest_hash(token)
    session.execute(
        select(func.pg_advisory_xact_lock(func.hashtextextended(digest, 0)))
    )
    owned = (Review.guest_hash == digest, Review.status == "pending")
    session.execute(delete(Review).where(*owned, Review.expires_at <= func.now()))
    return session.scalars(select(Review).where(*owned)).all()


def _prune_expired(session: Session) -> None:
    # Reclaim abandoned sessions in small batches without blocking other guests.
    expired = (
        select(Review.id)
        .where(Review.status == "pending", Review.expires_at <= func.now())
        .order_by(Review.expires_at)
        .limit(100)
        .with_for_update(skip_locked=True)
    )
    session.execute(delete(Review).where(Review.id.in_(expired)))


def submit_review(
    session: Session, ref: PullRequestRef, token: str | None
) -> tuple[Review, str, bool]:
    """Return the review, guest cookie and creation flag in the caller's transaction."""
    if token and (pending := _pending_for_guest(session, token)):
        for review in pending:
            if (
                review.owner.lower() == ref.owner.lower()
                and review.repository.lower() == ref.repository.lower()
                and review.pull_number == ref.pr_number
            ):
                return review, token, False

        if len(pending) >= MAX_PENDING_PER_GUEST:
            raise PendingLimitReached
    else:
        # Never adopt a client-supplied session identifier with no active reviews.
        _prune_expired(session)
        token = token_urlsafe(32)

    review = Review(
        owner=ref.owner,
        repository=ref.repository,
        pull_number=ref.pr_number,
        guest_hash=guest_hash(token),
    )
    session.add(review)
    session.flush()
    session.add(ReviewJob(review_id=review.id))
    return review, token, True


def find_review(session: Session, review_id: UUID, token: str) -> Review | None:
    return session.scalar(
        select(Review).where(
            Review.id == review_id,
            Review.guest_hash == guest_hash(token),
            Review.expires_at > func.now(),
        )
    )
