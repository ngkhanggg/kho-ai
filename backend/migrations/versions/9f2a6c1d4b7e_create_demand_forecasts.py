"""Persist monthly demand forecasts (KHOAI-162)."""
import sqlalchemy as sa
from alembic import op

revision = "9f2a6c1d4b7e"
down_revision = "87a1e472af01"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "demand_forecasts",
        sa.Column("forecast_id", sa.Uuid(), primary_key=True),
        sa.Column("shop_id", sa.Uuid(), sa.ForeignKey("shops.shop_id", ondelete="CASCADE"), nullable=False),
        sa.Column("product_id", sa.Uuid(), sa.ForeignKey("products.product_id", ondelete="CASCADE"), nullable=False),
        sa.Column("forecast_month", sa.Date(), nullable=False),
        sa.Column("predicted_quantity", sa.Numeric(14, 2)),
        sa.Column("method", sa.String(20), nullable=False),
        sa.Column("status", sa.String(12), nullable=False),
        sa.Column("reason", sa.String(32)),
        sa.Column("run_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("shop_id", "product_id", "forecast_month", name="uq_demand_forecasts_product_month"),
        sa.CheckConstraint("status IN ('REGULAR', 'FALLBACK', 'UNAVAILABLE')", name="ck_demand_forecasts_status"),
        sa.CheckConstraint("predicted_quantity >= 0", name="ck_demand_forecasts_non_negative"),
        sa.CheckConstraint(
            "(status = 'UNAVAILABLE') = (predicted_quantity IS NULL)",
            name="ck_demand_forecasts_quantity_matches_status",
        ),
    )
    op.create_index("ix_demand_forecasts_product_id", "demand_forecasts", ["product_id"])


def downgrade() -> None:
    op.drop_table("demand_forecasts")
