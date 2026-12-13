"""Add safety columns for remediation plans, approvals, and executions."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy import inspect

revision = "0006_remediation_safety"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)

    plan_cols = {c["name"] for c in inspector.get_columns("remediation_plans")}
    if "payload_hash" not in plan_cols:
        op.add_column(
            "remediation_plans",
            sa.Column("payload_hash", sa.String(length=64), nullable=True),
        )

    approval_cols = {c["name"] for c in inspector.get_columns("approvals")}
    for name, col in [
        ("approver_role", sa.Column("approver_role", sa.String(length=50), nullable=True)),
        ("payload_hash", sa.Column("payload_hash", sa.String(length=64), nullable=True)),
        ("expires_at", sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True)),
        ("revoked_at", sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True)),
        ("revoked_by", sa.Column("revoked_by", sa.String(length=120), nullable=True)),
    ]:
        if name not in approval_cols:
            op.add_column("approvals", col)

    exec_cols = {c["name"] for c in inspector.get_columns("executions")}
    if "started_at" not in exec_cols:
        op.add_column(
            "executions",
            sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        )


def downgrade() -> None:
    op.drop_column("executions", "started_at")
    op.drop_column("approvals", "revoked_by")
    op.drop_column("approvals", "revoked_at")
    op.drop_column("approvals", "expires_at")
    op.drop_column("approvals", "payload_hash")
    op.drop_column("approvals", "approver_role")
    op.drop_column("remediation_plans", "payload_hash")
