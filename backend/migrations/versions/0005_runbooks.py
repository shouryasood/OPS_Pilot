# -*- coding: utf-8 -*-
"""Runbook and deployment correlation additions.

Adds runbook storage table and deployment correlation metadata support.
"""

from alembic import op
from sqlalchemy import String, JSON, DateTime, Column, ForeignKey, Index, Table
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base

from app.models import Base

# revision identifiers, independent of database version
revision = "0005"

down_revision = "0004"


def upgrade():
    # Create runbooks table
    op.create_table(
        Runbook,
        Column("id", String(64), primary_key=True),
        Column("title", String(200), nullable=False),
        Column("service", String(120), nullable=False),
        Column("severity", String(16), nullable=False),
        Column("content", JSON, nullable=False),
        Column("metadata", JSON, nullable=False),
        Column("version", String(20), nullable=False),
        Column("created_at", DateTime(timezone=True), nullable=False),
        Column("updated_at", DateTime(timezone=True), nullable=False),
        Column("embedding", JSON, nullable=True),
        Index("ix_runbooks_service", "service"),
        Index("ix_runbooks_title", "title"),
    )

    # Create deployment correlation table (future expansion)
    op.create_table(
        Deployment,
        Column("id", UUID, primary_key=True, default=uuid4),
        Column("incident_id", UUID, ForeignKey("incidents.id"),
        Column("deployment_sha", String(40), nullable=False),
        Column("deployment_env", String(50), nullable=False),
        Column("correlation_score", String(20), nullable=False),
        Column("created_at", DateTime(timezone=True), nullable=False),
    )

    # Add deployment correlation JSON column to incidents table
    op.add_column(
        "incidents",
        Column("deployment_correlation", JSON, nullable=True),
    )


def downgrade():
    op.drop_column("incidents", "deployment_correlation")
    op.drop_table("deployments")
    op.drop_table("runbooks")