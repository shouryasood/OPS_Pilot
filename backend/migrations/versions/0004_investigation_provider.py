"""Record the selected AI provider for each investigation."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy import inspect

revision = "0004_investigation_provider"
down_revision = "0003_investigation_usage"
branch_labels = None
depends_on = None


def upgrade() -> None:
    existing = {
        column["name"]
        for column in inspect(op.get_bind()).get_columns("investigations")
    }
    if "provider" not in existing:
        op.add_column(
            "investigations", sa.Column("provider", sa.String(length=32), nullable=True)
        )


def downgrade() -> None:
    existing = {
        column["name"]
        for column in inspect(op.get_bind()).get_columns("investigations")
    }
    if "provider" in existing:
        op.drop_column("investigations", "provider")
