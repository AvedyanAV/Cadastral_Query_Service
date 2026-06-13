"""initial schema

Revision ID: 001
Revises:
Create Date: 2026-06-13 00:00:00.000000

"""

from typing import Sequence, Union

from alembic import op

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS query_history (
            id SERIAL PRIMARY KEY,
            cadastral_number VARCHAR(255) NOT NULL,
            latitude DOUBLE PRECISION NOT NULL,
            longitude DOUBLE PRECISION NOT NULL,
            request_data JSONB NOT NULL,
            response_data JSONB,
            result BOOLEAN,
            status VARCHAR(50) NOT NULL DEFAULT 'pending',
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            completed_at TIMESTAMPTZ
        )
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_query_history_cadastral_number
        ON query_history (cadastral_number)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_query_history_created_at
        ON query_history (created_at DESC)
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS idx_query_history_created_at")
    op.execute("DROP INDEX IF EXISTS idx_query_history_cadastral_number")
    op.execute("DROP TABLE IF EXISTS query_history")
