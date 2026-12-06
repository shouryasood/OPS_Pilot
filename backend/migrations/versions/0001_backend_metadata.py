"""Create a small backend schema marker table."""

from alembic import op
import sqlalchemy as sa

revision = "0001_backend_metadata"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "backend_metadata",
        sa.Column("key", sa.String(length=80), primary_key=True),
        sa.Column("value", sa.String(length=255), nullable=False),
    )
    op.execute(
        "INSERT INTO backend_metadata (key, value) "
        "VALUES ('schema_version', '1')"
    )


def downgrade() -> None:
    op.drop_table("backend_metadata")
