"""Truck unloading count: how long a truck must stand still in a hopper bay to count as one unload.

Revision ID: 0006
Revises: 0005
Create Date: 2026-11-24
"""

import sqlalchemy as sa
from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("detection_configs") as batch:
        batch.add_column(sa.Column("unload_min_s", sa.Float(), nullable=False, server_default="30"))


def downgrade() -> None:
    with op.batch_alter_table("detection_configs") as batch:
        batch.drop_column("unload_min_s")
