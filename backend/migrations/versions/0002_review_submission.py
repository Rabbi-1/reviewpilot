"""Persist private guest reviews and their pending dispatch records."""

import sqlalchemy as sa
from alembic import op

revision: str = "0002_review_submission"
down_revision: str | None = "0001_create_reviews"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    # Preserve pre-existing rows without granting a guest access or creating work.
    op.add_column("reviews", sa.Column("guest_hash", sa.Text()))
    op.add_column(
        "reviews",
        sa.Column("status", sa.Text(), nullable=False, server_default="legacy"),
    )
    op.alter_column("reviews", "status", server_default="pending")
    op.add_column(
        "reviews",
        sa.Column(
            "expires_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now() + interval '24 hours'"),
        ),
    )
    op.create_check_constraint(
        "ck_reviews_guest_status",
        "reviews",
        "(status = 'legacy' AND guest_hash IS NULL) OR "
        "(status = 'pending' AND guest_hash IS NOT NULL)",
    )
    op.create_index("ix_reviews_expires_at", "reviews", ["expires_at"])
    op.create_index(
        "uq_reviews_pending_guest_pr",
        "reviews",
        [
            "guest_hash",
            sa.text("lower(owner)"),
            sa.text("lower(repository)"),
            "pull_number",
        ],
        unique=True,
        postgresql_where=sa.text("status = 'pending'"),
    )
    op.create_table(
        "review_jobs",
        sa.Column(
            "review_id",
            sa.Uuid(),
            sa.ForeignKey("reviews.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("dispatched_at", sa.DateTime(timezone=True)),
    )


def downgrade() -> None:
    op.drop_table("review_jobs")
    op.drop_index("uq_reviews_pending_guest_pr", table_name="reviews")
    op.drop_index("ix_reviews_expires_at", table_name="reviews")
    op.drop_constraint("ck_reviews_guest_status", "reviews", type_="check")
    op.drop_column("reviews", "expires_at")
    op.drop_column("reviews", "status")
    op.drop_column("reviews", "guest_hash")
