"""session health foundations

Revision ID: 7a2f3c9e1b44
Revises: 57c292c2ee82
Create Date: 2026-04-20 00:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "7a2f3c9e1b44"
down_revision: Union[str, Sequence[str], None] = "57c292c2ee82"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "sessions",
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "sessions",
        sa.Column("deletion_reason", sa.Text(), nullable=True),
    )
    op.add_column(
        "sessions",
        sa.Column("last_health_check", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "sessions",
        sa.Column(
            "health",
            sa.String(length=32),
            nullable=False,
            server_default="healthy",
        ),
    )

    op.create_index(
        "ix_sessions_active",
        "sessions",
        ["deleted_at", "health"],
        postgresql_where=sa.text("deleted_at IS NULL"),
    )

    op.create_table(
        "git_operations_log",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column(
            "session_id",
            sa.String(length=36),
            sa.ForeignKey("sessions.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("operation", sa.String(length=64), nullable=False),
        sa.Column("outcome", sa.String(length=16), nullable=False),
        sa.Column("branch_name", sa.String(length=255), nullable=True),
        sa.Column("duration_ms", sa.Integer(), nullable=True),
        sa.Column("error", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index(
        "ix_git_operations_log_session",
        "git_operations_log",
        ["session_id", "created_at"],
    )


def downgrade() -> None:
    op.drop_index("ix_git_operations_log_session", table_name="git_operations_log")
    op.drop_table("git_operations_log")
    op.drop_index("ix_sessions_active", table_name="sessions")
    op.drop_column("sessions", "health")
    op.drop_column("sessions", "last_health_check")
    op.drop_column("sessions", "deletion_reason")
    op.drop_column("sessions", "deleted_at")
