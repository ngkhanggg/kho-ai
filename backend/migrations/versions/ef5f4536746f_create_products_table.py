""" create products table

Revision ID: ef5f4536746f
Revises: cf957101bf8b
"""
from alembic import op
import sqlalchemy as sa


revision = 'ef5f4536746f'
down_revision = 'cf957101bf8b'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "products",
        sa.Column("product_id", sa.Uuid(), primary_key=True),
        sa.Column(
        "shop_id",
        sa.Uuid(),
        sa.ForeignKey("shops.shop_id"),
        nullable=False,
        ),
        sa.Column("product_name", sa.Text(), nullable=False),
        sa.Column("sku", sa.Text(), nullable=False),
        sa.Column("product_category", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("unit_price", sa.Numeric(12, 2), nullable=False),
        sa.Column(
            "status",
            sa.String(20),
            nullable=False,
            server_default="ACTIVE",
        ),
        sa.UniqueConstraint("shop_id", "sku", name="uq_products_shop_id_sku"),
    )
    op.create_index("ix_products_shop_id", "products", ["shop_id"])


def downgrade() -> None:
    op.drop_index("ix_products_shop_id", table_name="products")
    op.drop_table("products")
