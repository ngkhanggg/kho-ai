""" add product image object key

Revision ID: c620de5e366a
Revises: d528e44fac37
"""
from alembic import op
import sqlalchemy as sa


revision = 'c620de5e366a'
down_revision = 'd528e44fac37'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "products",
        sa.Column("image_object_key", sa.Text(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("products", "image_object_key")
