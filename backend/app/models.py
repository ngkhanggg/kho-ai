from datetime import date, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Shop(Base):
    __tablename__ = "shops"

    shop_id: Mapped[UUID] = mapped_column(
        primary_key=True, default=uuid4, server_default=text("gen_random_uuid()")
    )
    name: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class User(Base):
    __tablename__ = "users"

    user_id: Mapped[UUID] = mapped_column(
        primary_key=True,default=uuid4, server_default=text("gen_random_uuid()")
    )
    shop_id: Mapped[UUID] = mapped_column(ForeignKey("shops.shop_id"))
    full_name: Mapped[str] = mapped_column(Text)
    email: Mapped[str] = mapped_column(Text)
    password_hash: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    __table_args__ = (
        UniqueConstraint("shop_id", name="users_one_account_per_shop"),
        Index("users_email_lower_uidx", func.lower(email), unique=True),
    )


class RevokedAccessToken(Base):
    __tablename__ = "revoked_access_tokens"

    jti: Mapped[UUID] = mapped_column(primary_key=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
class InventoryItem(Base):
    __tablename__ = "inventory_items"
    __table_args__ = (
        CheckConstraint("stock_quantity >= 0", name="ck_inventory_items_non_negative_stock"),
    )

    product_id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    shop_id: Mapped[UUID] = mapped_column(
        ForeignKey("shops.shop_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    stock_quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
class InventoryAdjustment(Base):
    __tablename__ = "inventory_adjustments"
    __table_args__ = (
        CheckConstraint(
            "adjustment_type IN ('increase', 'decrease', 'set')",
            name="ck_inventory_adjustments_type",
        ),
        CheckConstraint(
            "previous_quantity >= 0 AND new_quantity >= 0",
            name="ck_inventory_adjustments_non_negative_quantities",
        ),
        Index(
            "ix_inventory_adjustments_shop_product_created",
            "shop_id",
            "product_id",
            "created_at",
        ),
    )

    adjustment_id: Mapped[UUID] = mapped_column(
        primary_key=True, default=uuid4, server_default=text("gen_random_uuid()")
    )
    product_id: Mapped[UUID] = mapped_column(
        ForeignKey("inventory_items.product_id", ondelete="CASCADE"),
        nullable=False,
    )
    shop_id: Mapped[UUID] = mapped_column(
        ForeignKey("shops.shop_id", ondelete="CASCADE"),
        nullable=False,
    )
    user_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.user_id", ondelete="SET NULL"),
        nullable=True,
    )
    adjustment_type: Mapped[str] = mapped_column(Text, nullable=False)
    previous_quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    quantity_change: Mapped[int] = mapped_column(Integer, nullable=False)
    new_quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

class Product(Base):
    __tablename__ = "products"
    __table_args__ = (
        UniqueConstraint("shop_id", "sku", name="uq_products_shop_id_sku"),
        CheckConstraint("reorder_threshold >= 0", name="ck_product_threshold"),
    )

    product_id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    shop_id: Mapped[UUID] = mapped_column(
        ForeignKey("shops.shop_id"), index=True
    )
    reorder_threshold: Mapped[int | None] = mapped_column(Integer)
    image_object_key: Mapped[str | None] = mapped_column(Text, nullable=True)
    product_name: Mapped[str] = mapped_column(Text)
    sku: Mapped[str] = mapped_column(Text)
    product_category: Mapped[str] = mapped_column(Text)
    description: Mapped[str | None] = mapped_column(Text)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    status: Mapped[str] = mapped_column(
        String(20),
        default="ACTIVE",
        server_default="ACTIVE",
    )


class SalesRecord(Base):
    __tablename__ = "sales_records"
    __table_args__ = (
        CheckConstraint("total_amount >= 0", name="ck_sales_records_non_negative_total_amount"),
    )

    sale_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    shop_id: Mapped[UUID] = mapped_column(ForeignKey("shops.shop_id"), nullable=False, index=True)
    sale_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    total_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class SaleItem(Base):
    __tablename__ = "sale_items"
    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_sale_items_positive_quantity"),
        CheckConstraint("selling_price >= 0", name="ck_sale_items_non_negative_selling_price"),
        CheckConstraint("subtotal >= 0", name="ck_sale_items_non_negative_subtotal"),
    )

    sale_item_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    sale_id: Mapped[int] = mapped_column(ForeignKey("sales_records.sale_id"), nullable=False, index=True)
    product_id: Mapped[UUID] = mapped_column(ForeignKey("products.product_id"), nullable=False, index=True)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    selling_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    subtotal: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)


class StockAlert(Base):
    __tablename__ = "stock_alerts"
    __table_args__ = (
        Index(
            "uq_current_stock_alert", "shop_id", "product_id", unique=True,
            postgresql_where=text("resolved_at IS NULL"),
            sqlite_where=text("resolved_at IS NULL"),
        ),
    )

    alert_id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    shop_id: Mapped[UUID] = mapped_column(ForeignKey("shops.shop_id"))
    product_id: Mapped[UUID] = mapped_column(ForeignKey("products.product_id", ondelete="CASCADE"))
    alert_type: Mapped[str] = mapped_column(String(16))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class DemandForecast(Base):
    __tablename__ = "demand_forecasts"
    __table_args__ = (
        UniqueConstraint("shop_id", "product_id", "forecast_month", name="uq_demand_forecasts_product_month"),
        CheckConstraint("status IN ('REGULAR', 'FALLBACK', 'UNAVAILABLE')", name="ck_demand_forecasts_status"),
        CheckConstraint("predicted_quantity >= 0", name="ck_demand_forecasts_non_negative"),
        CheckConstraint(
            "(status = 'UNAVAILABLE') = (predicted_quantity IS NULL)",
            name="ck_demand_forecasts_quantity_matches_status",
        ),
    )

    forecast_id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    shop_id: Mapped[UUID] = mapped_column(ForeignKey("shops.shop_id", ondelete="CASCADE"))
    product_id: Mapped[UUID] = mapped_column(ForeignKey("products.product_id", ondelete="CASCADE"), index=True)
    forecast_month: Mapped[date] = mapped_column(Date)
    predicted_quantity: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    method: Mapped[str] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(12))
    reason: Mapped[str | None] = mapped_column(String(32))
    run_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))