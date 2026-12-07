"""Track model and bounded-usage metadata for investigations."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy import inspect

revision = "0003_investigation_usage"
down_revision = "0002_incident_domain"
branch_labels = None
depends_on = None


def upgrade() -> None:
    existing = {
        column["name"]
        for column in inspect(op.get_bind()).get_columns("investigations")
    }
    columns = [
        sa.Column("model", sa.String(120), nullable=True),
        sa.Column("prompt_version", sa.String(80), nullable=True),
        sa.Column("input_tokens", sa.Integer(), nullable=True),
        sa.Column("output_tokens", sa.Integer(), nullable=True),
        sa.Column("estimated_cost_usd", sa.Numeric(10, 6), nullable=True),
        sa.Column("error_code", sa.String(40), nullable=True),
    ]
    for column in columns:
        if column.name not in existing:
            op.add_column("investigations", column)


def downgrade() -> None:
    existing = {
        column["name"]
        for column in inspect(op.get_bind()).get_columns("investigations")
    }
    for name in (
        "error_code",
        "estimated_cost_usd",
        "output_tokens",
        "input_tokens",
        "prompt_version",
        "model",
    ):
        if name in existing:
            op.drop_column("investigations", name)
