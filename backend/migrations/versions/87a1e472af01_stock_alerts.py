"""Persist item thresholds and alert occurrences."""
import sqlalchemy as sa
from alembic import op

revision = "87a1e472af01"
down_revision = "c620de5e366a"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("products", sa.Column("reorder_threshold", sa.Integer()))
    op.create_check_constraint("ck_product_threshold", "products", "reorder_threshold >= 0")
    op.create_table(
        "stock_alerts",
        sa.Column("alert_id", sa.Uuid(), primary_key=True),
        sa.Column("shop_id", sa.Uuid(), sa.ForeignKey("shops.shop_id"), nullable=False),
        sa.Column("product_id", sa.Uuid(), sa.ForeignKey("products.product_id", ondelete="CASCADE"), nullable=False),
        sa.Column("alert_type", sa.String(16), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("acknowledged_at", sa.DateTime(timezone=True)),
        sa.Column("resolved_at", sa.DateTime(timezone=True)),
    )
    op.create_index(
        "uq_current_stock_alert", "stock_alerts", ["shop_id", "product_id"],
        unique=True, postgresql_where=sa.text("resolved_at IS NULL"),
    )
    op.execute("""
        INSERT INTO stock_alerts (alert_id, shop_id, product_id, alert_type)
        SELECT gen_random_uuid(), p.shop_id, p.product_id, 'LOW_STOCK'
        FROM products p JOIN inventory_items i USING (shop_id, product_id)
        WHERE p.status = 'ACTIVE' AND i.stock_quantity <= COALESCE(p.reorder_threshold, 3)
    """)


def downgrade() -> None:
    op.drop_table("stock_alerts")
    op.drop_constraint("ck_product_threshold", "products", type_="check")
    op.drop_column("products", "reorder_threshold")
