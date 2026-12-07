"""Record the selected AI provider for each investigation."""

import sqlalchemy as sa
from alembic import op

revision = "0004_investigation_provider"
down_revision = "0003_investigation_usage"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "investigations", sa.Column("provider", sa.String(length=32), nullable=True)
    )


def downgrade() -> None:
    op.drop_column("investigations", "provider")
