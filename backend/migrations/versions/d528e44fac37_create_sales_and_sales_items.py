"""Create sales records and sale items.

Revision ID: d528e44fac37
Revises: c76c91c08b26
"""
import sqlalchemy as sa
from alembic import op


revision = 'd528e44fac37'
down_revision = 'c76c91c08b26'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "sales_records",
        sa.Column("sale_id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("shop_id", sa.Uuid(), sa.ForeignKey("shops.shop_id"), nullable=False),
        sa.Column("sale_date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("total_amount", sa.Numeric(12, 2), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint("total_amount >= 0", name="ck_sales_records_non_negative_total_amount"),
    )

    op.create_table(
        "sale_items",
        sa.Column("sale_item_id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column(
            "sale_id", sa.Integer(), sa.ForeignKey("sales_records.sale_id"), nullable=False
        ),
        sa.Column(
            "product_id",
            sa.Uuid(),
            sa.ForeignKey("products.product_id"),
            nullable=False,
        ),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("selling_price", sa.Numeric(12, 2), nullable=False),
        sa.Column("subtotal", sa.Numeric(12, 2), nullable=False),
        sa.CheckConstraint("quantity > 0", name="ck_sale_items_positive_quantity"),
        sa.CheckConstraint("selling_price >= 0", name="ck_sale_items_non_negative_selling_price"),
        sa.CheckConstraint("subtotal >= 0", name="ck_sale_items_non_negative_subtotal"),
    )
    op.create_index("ix_sales_records_shop_id", "sales_records", ["shop_id"])
    op.create_index("ix_sale_items_sale_id", "sale_items", ["sale_id"])
    op.create_index("ix_sale_items_product_id", "sale_items", ["product_id"])


def downgrade() -> None:
    op.drop_table("sale_items")
    op.drop_table("sales_records")
