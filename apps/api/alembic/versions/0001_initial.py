"""initial schema — incidents, simulators, resolution steps, distractors, runs.

Revision ID: 0001
Revises:
Create Date: 2026-07-10
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")

    op.create_table(
        "incidents",
        sa.Column("id", sa.String(length=128), primary_key=True),
        sa.Column("title", sa.Text, nullable=False),
        sa.Column("company", sa.Text, nullable=False),
        sa.Column("industry", sa.Text, nullable=False),
        sa.Column("category", sa.Text, nullable=False),
        sa.Column("impact", sa.String(length=16), nullable=False),
        sa.Column("occurred_on", sa.Date, nullable=False),
        sa.Column("summary", sa.Text, nullable=False),
        sa.Column("impact_details", sa.JSON, nullable=False, server_default="[]"),
        sa.Column("learnings", sa.JSON, nullable=False, server_default="[]"),
        sa.Column("source_url", sa.Text, nullable=False),
        sa.Column("source_label", sa.Text, nullable=False),
        sa.Column("source_id", sa.String(length=64), nullable=False),
        sa.Column("quality_score", sa.Integer, nullable=True),
        sa.Column("embedding", Vector(384), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )
    op.create_index("ix_incidents_impact", "incidents", ["impact"])
    op.create_index("ix_incidents_occurred_on", "incidents", ["occurred_on"])
    op.create_index("ix_incidents_industry", "incidents", ["industry"])
    op.create_index("ix_incidents_category", "incidents", ["category"])
    op.create_index("ix_incidents_source_url", "incidents", ["source_url"], unique=True)
    op.execute(
        "CREATE INDEX ix_incidents_title_trgm ON incidents USING gin (title gin_trgm_ops)"
    )

    op.create_table(
        "simulators",
        sa.Column("id", sa.String(length=128), primary_key=True),
        sa.Column(
            "incident_id",
            sa.String(length=128),
            sa.ForeignKey("incidents.id", ondelete="CASCADE"),
            nullable=False,
            unique=True,
        ),
        sa.Column("title", sa.Text, nullable=False),
        sa.Column("opening_prompt", sa.Text, nullable=False),
        sa.Column("shortest_path", sa.Integer, nullable=False),
        sa.Column("distractors", sa.JSON, nullable=False, server_default="[]"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )

    op.create_table(
        "resolution_steps",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column(
            "simulator_id",
            sa.String(length=128),
            sa.ForeignKey("simulators.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("step_order", sa.Integer, nullable=False),
        sa.Column("action", sa.Text, nullable=False),
        sa.Column("rationale", sa.Text, nullable=False),
        sa.Column("outcome", sa.Text, nullable=False),
        sa.UniqueConstraint("simulator_id", "step_order", name="uq_step_order"),
    )

    op.create_table(
        "simulator_runs",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column(
            "simulator_id",
            sa.String(length=128),
            sa.ForeignKey("simulators.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("user_ref", sa.String(length=128), nullable=True),
        sa.Column("chosen_steps", sa.JSON, nullable=False, server_default="[]"),
        sa.Column("overlap_required", sa.Integer, nullable=False, server_default="0"),
        sa.Column("total_steps", sa.Integer, nullable=False, server_default="0"),
        sa.Column("distractors_taken", sa.Integer, nullable=False, server_default="0"),
        sa.Column(
            "started_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_runs_simulator_id", "simulator_runs", ["simulator_id"])


def downgrade() -> None:
    op.drop_index("ix_runs_simulator_id", table_name="simulator_runs")
    op.drop_table("simulator_runs")
    op.drop_table("resolution_steps")
    op.drop_table("simulators")
    op.execute("DROP INDEX IF EXISTS ix_incidents_title_trgm")
    op.drop_index("ix_incidents_source_url", table_name="incidents")
    op.drop_index("ix_incidents_category", table_name="incidents")
    op.drop_index("ix_incidents_industry", table_name="incidents")
    op.drop_index("ix_incidents_occurred_on", table_name="incidents")
    op.drop_index("ix_incidents_impact", table_name="incidents")
    op.drop_table("incidents")
