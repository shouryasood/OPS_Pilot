"""Add incident management domain tables."""

from alembic import op

from app.models import Base

revision = "0002_incident_domain"
down_revision = "0001_backend_metadata"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # The baseline metadata table remains owned by revision 0001.
    domain_tables = [
        table
        for table in Base.metadata.sorted_tables
        if table.name != "backend_metadata"
    ]
    Base.metadata.create_all(bind=op.get_bind(), tables=domain_tables)


def downgrade() -> None:
    domain_tables = [
        table
        for table in reversed(Base.metadata.sorted_tables)
        if table.name != "backend_metadata"
    ]
    Base.metadata.drop_all(bind=op.get_bind(), tables=domain_tables)
