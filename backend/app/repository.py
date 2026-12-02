from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4
from typing import Literal
from datetime import datetime, timezone

from sqlalchemy import func, select, desc
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Shop, User, InventoryAdjustment, InventoryItem, Product
from app.ports import UserRecord
from app.ports import InventoryAdjustmentRecord
class PostgreUserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    @staticmethod
    def _to_record(user: User) -> UserRecord:
        return UserRecord(
        user_id=user.user_id,
        shop_id=user.shop_id,
        full_name=user.full_name,
        email = user.email,
        password_hash=user.password_hash,
        created_at=user.created_at,
        last_login_at=user.last_login_at
        )

    def get_by_email(self, email: str) -> UserRecord | None:
        normalized = email.strip().lower()
        query = select(User).where(func.lower(User.email) == normalized)
        user = self.db.scalar(query)
        return self._to_record(user) if user else None

    def get_by_id(self, user_id: UUID) -> UserRecord | None:
        user = self.db.get(User,user_id)
        return self._to_record(user) if user else None

    def create_user_with_shop(
        self, full_name: str, shop_name: str, email, password_hash:str) -> UserRecord:
        normalized_email = email.strip().lower()
        shop = Shop(name=shop_name.strip())
        self.db.add(shop)
        self.db.flush()

        user = User(
            full_name=full_name.strip(),
            shop_id=shop.shop_id,
            email=normalized_email,
            password_hash=password_hash
            )
        self.db.add(user)

        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ValueError("Duplicate email") from exc

        self.db.refresh(user)
        return self._to_record(user)

    def update_last_login(self, user_id: UUID, login_time: datetime) -> None:
        user = self.db.get(User,user_id)
        if user:
            user.last_login_at = login_time
            self.db.commit()
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import InventoryItem
from app.ports import InventoryRecord


class PostgreInventoryRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def list_by_shop(self, shop_id: UUID) -> list[InventoryRecord]:
        rows = self._db.scalars(
            select(InventoryItem).where(InventoryItem.shop_id == shop_id)
        ).all()
        return [
            InventoryRecord(
                product_id=row.product_id,
                shop_id=row.shop_id,
                stock_quantity=row.stock_quantity,
                updated_at=row.updated_at,
            )
            for row in rows
        ]

    def get_by_product(
        self, shop_id: UUID, product_id: UUID
    ) -> InventoryRecord | None:
        row = self._db.scalar(
            select(InventoryItem).where(
                InventoryItem.shop_id == shop_id,
                InventoryItem.product_id == product_id,
            )
        )
        if row is None:
            return None
        return InventoryRecord(
            product_id=row.product_id,
            shop_id=row.shop_id,
            stock_quantity=row.stock_quantity,
            updated_at=row.updated_at,
        )
    def adjust_stock(
        self,
        shop_id: UUID,
        product_id: UUID,
        user_id: UUID,
        adjustment_type: Literal["increase", "decrease", "set"],
        quantity: int,
        reason: str,
    ) -> InventoryAdjustmentRecord:
        try:
            item = self._db.scalar(
                select(InventoryItem)
                .where(
                    InventoryItem.shop_id == shop_id,
                    InventoryItem.product_id == product_id,
                )
                .with_for_update()
            )
            if item is None:
                raise KeyError("Product could not be found.")

            previous_quantity = item.stock_quantity
            if adjustment_type == "increase":
                new_quantity = previous_quantity + quantity
            elif adjustment_type == "decrease":
                new_quantity = previous_quantity - quantity
            else:
                new_quantity = quantity

            if new_quantity < 0:
                raise ValueError("Stock quantity cannot be negative")

            now = datetime.now(timezone.utc)
            item.stock_quantity = new_quantity
            item.updated_at = now

            adjustment = InventoryAdjustment(
                product_id=product_id,
                shop_id=shop_id,
                user_id=user_id,
                adjustment_type=adjustment_type,
                previous_quantity=previous_quantity,
                quantity_change=new_quantity - previous_quantity,
                new_quantity=new_quantity,
                reason=reason.strip(),
                created_at=now,
            )
            self._db.add(adjustment)
            self._db.commit()
            self._db.refresh(adjustment)
        except Exception:
            self._db.rollback()
            raise

        return InventoryAdjustmentRecord(
            adjustment_id=adjustment.adjustment_id,
            product_id=adjustment.product_id,
            shop_id=adjustment.shop_id,
            user_id=adjustment.user_id,
            adjustment_type=adjustment.adjustment_type,  # type: ignore[arg-type]
            previous_quantity=adjustment.previous_quantity,
            quantity_change=adjustment.quantity_change,
            new_quantity=adjustment.new_quantity,
            reason=adjustment.reason,
            created_at=adjustment.created_at,
        )

    def list_adjustments(
        self, shop_id: UUID, product_id: UUID
    ) -> list[InventoryAdjustmentRecord] | None:
        item = self._db.scalar(
            select(InventoryItem).where(
                InventoryItem.shop_id == shop_id,
                InventoryItem.product_id == product_id,
            )
        )
        if item is None:
            return None

        rows = self._db.scalars(
            select(InventoryAdjustment)
            .where(
                InventoryAdjustment.shop_id == shop_id,
                InventoryAdjustment.product_id == product_id,
            )
            .order_by(desc(InventoryAdjustment.created_at))
        ).all()

        return [
            InventoryAdjustmentRecord(
                adjustment_id=row.adjustment_id,
                product_id=row.product_id,
                shop_id=row.shop_id,
                user_id=row.user_id,
                adjustment_type=row.adjustment_type,  # type: ignore[arg-type]
                previous_quantity=row.previous_quantity,
                quantity_change=row.quantity_change,
                new_quantity=row.new_quantity,
                reason=row.reason,
                created_at=row.created_at,
            )
            for row in rows
        ]

class DuplicateProductSKUError(ValueError):
    pass

class PostgreProductRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def list_products(self, shop_id: UUID) -> list[Product]:
        statement = (
            select(Product)
            .where(
                Product.shop_id == shop_id,
                Product.status == "ACTIVE",
            )
            .order_by(Product.product_name, Product.product_id)
        )
        return list(self._db.scalars(statement))

    def get_product(self, shop_id: UUID, product_id: UUID) -> Product | None:
        statement = (
            select(Product)
            .where(
                Product.shop_id == shop_id,
                Product.product_id == product_id)
        )
        return self._db.scalar(statement)

    def create_product(
        self,
        shop_id: UUID,
        product_name: str,
        sku: str,
        product_category: str,
        description: str | None,
        unit_price: Decimal
    ) -> Product:
        new_product = Product(
            product_id=uuid4(),
            shop_id=shop_id,
            product_name=product_name.strip(),
            sku=sku.strip(),
            product_category=product_category.strip(),
            description=description.strip() if description else None,
            unit_price=unit_price
        )
        inventory_item = InventoryItem(
            product_id=new_product.product_id,
            shop_id=shop_id,
            stock_quantity=0,
        )
        self._db.add_all([new_product, inventory_item])
        self._commit_product()
        self._db.refresh(new_product)
        return new_product

    def update_product(
        self,
        shop_id: UUID,
        product_id: UUID,
        product_name: str | None = None,
        sku: str | None = None,
        product_category: str | None = None,
        description: str | None = None,
        unit_price: Decimal | None = None,
        *,
        update_description: bool = False,
    ) -> Product | None:
        product = self.get_product(shop_id, product_id)
        if product is None:
            return None

        if product_name is not None:
            product.product_name = product_name.strip()
        if sku is not None:
            product.sku = sku.strip()
        if product_category is not None:
            product.product_category = product_category.strip()
        if update_description or description is not None:
            product.description = description.strip() if description else None
        if unit_price is not None:
            product.unit_price = unit_price

        self._commit_product()
        self._db.refresh(product)
        return product

    def deactivate_product(self, shop_id: UUID, product_id: UUID) -> bool:
            product = self.get_product(shop_id, product_id)
            if product is None:
                return False

            product.status = "INACTIVE"
            self._db.commit()
            return True

    def _commit_product(self) -> None:
        try:
            self._db.commit()
        except IntegrityError as exc:
            self._db.rollback()

            postgres_constraint = getattr(
                getattr(exc.orig, "diag", None), "constraint_name", None
            )
            sqlite_duplicate_sku = (
                str(exc.orig)
                == "UNIQUE constraint failed: products.shop_id, products.sku"
            )

            if postgres_constraint == "uq_products_shop_id_sku" or sqlite_duplicate_sku:
                raise DuplicateProductSKUError(
                    "A product with this SKU already exists."
                ) from exc
            raise
