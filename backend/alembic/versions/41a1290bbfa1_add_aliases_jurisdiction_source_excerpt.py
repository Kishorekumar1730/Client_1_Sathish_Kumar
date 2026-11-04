"""add_aliases_jurisdiction_source_excerpt

Revision ID: 41a1290bbfa1
Revises: 30412b691fad
Create Date: 2026-10-13 18:15:00.000000

"""
from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = '41a1290bbfa1'
down_revision: str | Sequence[str] | None = '30412b691fad'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Use if_not_exists logic via raw DDL for safe idempotency
    op.execute("ALTER TABLE schemes ADD COLUMN IF NOT EXISTS aliases JSON DEFAULT '[]'::json;")
    op.execute("ALTER TABLE schemes ADD COLUMN IF NOT EXISTS jurisdiction VARCHAR(100) DEFAULT 'Central';")
    op.execute("ALTER TABLE schemes ADD COLUMN IF NOT EXISTS source_excerpt TEXT;")


def downgrade() -> None:
    op.drop_column('schemes', 'source_excerpt')
    op.drop_column('schemes', 'jurisdiction')
    op.drop_column('schemes', 'aliases')
