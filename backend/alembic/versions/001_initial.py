"""initial submissions table

Revision ID: 001_initial
Revises:
Create Date: 2026-06-11
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "submissions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("recharge_type", sa.String(length=50), nullable=False),
        sa.Column("recharge_amount", sa.String(length=50), nullable=False),
        sa.Column("recharge_code", sa.Text(), nullable=False),
        sa.Column("currency", sa.String(length=10), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=20), server_default="pending", nullable=False),
        sa.Column("approval_token", sa.String(length=255), nullable=True),
        sa.Column("reject_token", sa.String(length=255), nullable=True),
        sa.Column("verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("ip_address", sa.String(length=45), nullable=True),
        sa.Column("user_agent", sa.Text(), nullable=True),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_submissions_status", "submissions", ["status"], unique=False)
    op.create_index("idx_submissions_created_at", "submissions", ["created_at"], unique=False)
    op.create_index("idx_submissions_email", "submissions", ["email"], unique=False)
    op.create_index(op.f("ix_submissions_approval_token"), "submissions", ["approval_token"], unique=False)
    op.create_index(op.f("ix_submissions_reject_token"), "submissions", ["reject_token"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_submissions_reject_token"), table_name="submissions")
    op.drop_index(op.f("ix_submissions_approval_token"), table_name="submissions")
    op.drop_index("idx_submissions_email", table_name="submissions")
    op.drop_index("idx_submissions_created_at", table_name="submissions")
    op.drop_index("idx_submissions_status", table_name="submissions")
    op.drop_table("submissions")
