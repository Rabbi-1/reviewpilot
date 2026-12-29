from datetime import datetime
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Text, func, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Review(Base):
    __tablename__ = "reviews"

    id: Mapped[UUID] = mapped_column(
        primary_key=True, server_default=func.gen_random_uuid()
    )
    owner: Mapped[str] = mapped_column(Text)
    repository: Mapped[str] = mapped_column(Text)
    pull_number: Mapped[int] = mapped_column()
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    # Only rows from before guest submissions have no owner session.
    guest_hash: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text, server_default="pending")
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=text("now() + interval '24 hours'"),
        index=True,
    )
    __table_args__ = (
        CheckConstraint("pull_number > 0", name="ck_reviews_pull_number_positive"),
        CheckConstraint(
            "(status = 'legacy' AND guest_hash IS NULL) OR "
            "(status = 'pending' AND guest_hash IS NOT NULL)",
            name="ck_reviews_guest_status",
        ),
        Index(
            "uq_reviews_pending_guest_pr",
            guest_hash,
            func.lower(owner),
            func.lower(repository),
            pull_number,
            unique=True,
            postgresql_where=status == "pending",
        ),
    )


class ReviewJob(Base):
    """One durable dispatch record per submitted review."""

    __tablename__ = "review_jobs"

    review_id: Mapped[UUID] = mapped_column(
        ForeignKey("reviews.id", ondelete="CASCADE"), primary_key=True
    )
    dispatched_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
