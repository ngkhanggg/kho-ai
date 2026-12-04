"""Backfill inventory rows for existing products.

Revision ID: c76c91c08b26
Revises: ef5f4536746f
"""

from alembic import op


revision = "c76c91c08b26"
down_revision = "ef5f4536746f"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO inventory_items (product_id, shop_id, stock_quantity)
        SELECT p.product_id, p.shop_id, 0
        FROM products AS p
        WHERE NOT EXISTS (
            SELECT 1
            FROM inventory_items AS i
            WHERE i.product_id = p.product_id
        )
        ON CONFLICT (product_id) DO NOTHING
        """
    )


def downgrade() -> None:
    # Backfilled rows may since have gained stock and history.
    pass
