"""add session_api_keys table

Revision ID: 57c292c2ee82
Revises: f3f1f3b009b0
Create Date: 2026-04-19 14:59:04.001868

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "57c292c2ee82"
down_revision: Union[str, Sequence[str], None] = "f3f1f3b009b0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "session_api_keys",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column(
            "session_id",
            sa.dialects.postgresql.UUID(as_uuid=True),
            sa.ForeignKey("sessions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("key_hash", sa.String(64), nullable=False, unique=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_used_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index(
        "idx_session_api_keys_hash",
        "session_api_keys",
        ["key_hash"],
    )
    op.create_index(
        "idx_session_api_keys_session",
        "session_api_keys",
        ["session_id"],
    )


def downgrade() -> None:
    op.drop_index("idx_session_api_keys_session", table_name="session_api_keys")
    op.drop_index("idx_session_api_keys_hash", table_name="session_api_keys")
    op.drop_table("session_api_keys")
