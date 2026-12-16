from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4
from typing import Literal
from datetime import datetime, timezone

from sqlalchemy import func, select, desc , asc, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.stock_alerts import sync_product
from app.models import (
    InventoryAdjustment,
    InventoryItem,
    Product,
    SaleItem,
    SalesRecord,
    Shop,
    User,
)
from app.ports import (
    SaleDetailRecord,
    SaleItemRecord,
    SaleSummaryRecord,
    UserRecord,
    InventoryAdjustmentRecord
)
from app.schema import SalesItemRequest, SalesItemResponse, SalesRecordResponse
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
            adjustment = self.stage_stock_adjustment(
                shop_id=shop_id,
                product_id=product_id,
                user_id=user_id,
                adjustment_type=adjustment_type,
                quantity=quantity,
                reason=reason,
            )
            self._db.flush()  # Ensure adjustment_id is generated before commit
            self._db.refresh(adjustment)
            product_row = self._db.execute(
            select(Product.product_name, Product.sku).where(
                Product.product_id == product_id,
                Product.shop_id == shop_id,
            )
            ).first()
            user_name = self._db.scalar(
            select(User.full_name).where(User.user_id == user_id)
            )
            record = InventoryAdjustmentRecord(
                adjustment_id=adjustment.adjustment_id,
                product_id=adjustment.product_id,
                shop_id=adjustment.shop_id,
                user_id=adjustment.user_id,
                user_name=user_name,
                product_name=product_row[0] if product_row else None,
                sku=product_row[1] if product_row else None,
                adjustment_type=adjustment.adjustment_type,  # type: ignore[arg-type]
                previous_quantity=adjustment.previous_quantity,
                quantity_change=adjustment.quantity_change,
                new_quantity=adjustment.new_quantity,
                reason=adjustment.reason,
                created_at=adjustment.created_at,
            )
            self._db.commit()
        except Exception:
            self._db.rollback()
            raise
        return record

    def stage_stock_adjustment(
        self,
        shop_id: UUID,
        product_id: UUID,
        user_id: UUID,
        adjustment_type: Literal["increase", "decrease", "set"],
        quantity: int,
        reason: str,
    ) -> InventoryAdjustment:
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
        sync_product(self._db, shop_id, product_id)
        return adjustment

    def _query_adjustments(
        self,
        shop_id: UUID,
        *,
        product_id: UUID | None = None,
        adjustment_type: Literal["increase", "decrease", "set"] | None = None,
        search: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        sort_order: Literal["asc", "desc"] = "desc",
        limit: int = 50,
        offset: int = 0,
    ) -> list[InventoryAdjustmentRecord]:
        stmt = (
            select(
                InventoryAdjustment,
                Product.product_name,
                Product.sku,
                User.full_name,
            )
            .outerjoin(Product, Product.product_id == InventoryAdjustment.product_id)
            .outerjoin(User, User.user_id == InventoryAdjustment.user_id)
            .where(InventoryAdjustment.shop_id == shop_id)
        )

        if product_id is not None:
            stmt = stmt.where(InventoryAdjustment.product_id == product_id)
        if adjustment_type is not None:
            stmt = stmt.where(InventoryAdjustment.adjustment_type == adjustment_type)
        if start_date is not None:
            stmt = stmt.where(InventoryAdjustment.created_at >= start_date)
        if end_date is not None:
            stmt = stmt.where(InventoryAdjustment.created_at <= end_date)
        if search and search.strip():
            pattern = f"%{search.strip().lower()}%"
            stmt = stmt.where(
                or_(
                    func.lower(InventoryAdjustment.reason).like(pattern),
                    func.lower(func.coalesce(Product.product_name, "")).like(pattern),
                    func.lower(func.coalesce(Product.sku, "")).like(pattern),
                )
            )
        if search and search.strip():
            escaped = (
                search.strip()
                .lower()
                .replace("\\", "\\\\")
                .replace("%", "\\%")
                .replace("_", "\\_")
            )
            pattern = f"%{escaped}%"
            stmt = stmt.where(
                or_(
                    func.lower(InventoryAdjustment.reason).like(pattern, escape="\\"),
                    func.lower(func.coalesce(Product.product_name, "")).like(
                        pattern, escape="\\"
                    ),
                    func.lower(func.coalesce(Product.sku, "")).like(
                        pattern, escape="\\"
                    ),
                )
            )

        if sort_order == "asc":
            stmt = stmt.order_by(
                asc(InventoryAdjustment.created_at),
                asc(InventoryAdjustment.adjustment_id),
            )
        else:
            stmt = stmt.order_by(
                desc(InventoryAdjustment.created_at),
                desc(InventoryAdjustment.adjustment_id),
            )

        order_col = (
            asc(InventoryAdjustment.created_at)
            if sort_order == "asc"
            else desc(InventoryAdjustment.created_at)
        )
        stmt = stmt.order_by(order_col).limit(limit).offset(offset)

        rows = self._db.execute(stmt).all()
        return [
            InventoryAdjustmentRecord(
                adjustment_id=adj.adjustment_id,
                product_id=adj.product_id,
                shop_id=adj.shop_id,
                user_id=adj.user_id,
                user_name=user_name,
                product_name=product_name,
                sku=sku,
                adjustment_type=adj.adjustment_type,  # type: ignore[arg-type]
                previous_quantity=adj.previous_quantity,
                quantity_change=adj.quantity_change,
                new_quantity=adj.new_quantity,
                reason=adj.reason,
                created_at=adj.created_at,
            )
            for adj, product_name, sku, user_name in rows
        ]
    def list_adjustments(
        self,
        shop_id: UUID,
        product_id: UUID,
        *,
        adjustment_type: Literal["increase", "decrease", "set"] | None = None,
        search: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        sort_order: Literal["asc", "desc"] = "desc",
        limit: int = 50,
        offset: int = 0,
    ) -> list[InventoryAdjustmentRecord] | None:
        item = self._db.scalar(
            select(InventoryItem).where(
                InventoryItem.shop_id == shop_id,
                InventoryItem.product_id == product_id,
            )
        )
        if item is None:
            return None

        return self._query_adjustments(
            shop_id,
            product_id=product_id,
            adjustment_type=adjustment_type,
            search=search,
            start_date=start_date,
            end_date=end_date,
            sort_order=sort_order,
            limit=limit,
            offset=offset,
        )
    def list_shop_adjustments(
        self,
        shop_id: UUID,
        *,
        product_id: UUID | None = None,
        adjustment_type: Literal["increase", "decrease", "set"] | None = None,
        search: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        sort_order: Literal["asc", "desc"] = "desc",
        limit: int = 50,
        offset: int = 0,
    ) -> list[InventoryAdjustmentRecord]:
        return self._query_adjustments(
            shop_id,
            product_id=product_id,
            adjustment_type=adjustment_type,
            search=search,
            start_date=start_date,
            end_date=end_date,
            sort_order=sort_order,
            limit=limit,
            offset=offset,
        )
class DuplicateProductSKUError(ValueError):
    pass

class PostgreProductRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def list_products(self, shop_id: UUID, *, include_inactive: bool = False) -> list[Product]:
        statement = select(Product).where(Product.shop_id == shop_id)
        if not include_inactive:
            statement = statement.where(Product.status == "ACTIVE")
        statement = statement.order_by(Product.product_name, Product.product_id)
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
        unit_price: Decimal,
        reorder_threshold: int | None = None,
    ) -> Product:
        new_product = Product(
            product_id=uuid4(),
            shop_id=shop_id,
            product_name=product_name.strip(),
            sku=sku.strip(),
            product_category=product_category.strip(),
            description=description.strip() if description else None,
            unit_price=unit_price,
            reorder_threshold=reorder_threshold,
        )
        inventory_item = InventoryItem(
            product_id=new_product.product_id,
            shop_id=shop_id,
            stock_quantity=0,
        )
        self._db.add_all([new_product, inventory_item])
        self._commit_product(new_product)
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
        reorder_threshold: int | None = None,
        update_threshold: bool = False,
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

        if update_threshold:
            product.reorder_threshold = reorder_threshold

        self._commit_product(product)
        self._db.refresh(product)
        return product

    def deactivate_product(self, shop_id: UUID, product_id: UUID) -> bool:
            product = self.get_product(shop_id, product_id)
            if product is None:
                return False

            product.status = "INACTIVE"
            self._commit_product(product)
            return True

    def _commit_product(self, product: Product) -> None:
        try:
            sync_product(self._db, product.shop_id, product.product_id)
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
class PostgreSalesRepository:
    def __init__(self, db:Session) -> None:
        self._db = db
    def record_sale(
            self,
            *, # all following parameters must be passed as keyword arguments
            shop_id: UUID,
            user_id: UUID,
            items: list[SalesItemRequest],
        ) -> SalesRecordResponse:
            # If the items list is empty, raise an error
            if not items:
                raise ValueError("A sale must contain at least one item.")
            with self._db.begin():
                product_ids = {item.product_id for item in items} # Get all the product IDs from the items
                active_product_ids = set(
                    self._db.scalars(
                        select(Product.product_id)
                        .where( # Check if all product IDs exist and are active in the database
                            Product.shop_id == shop_id,
                            Product.product_id.in_(product_ids),
                            Product.status == "ACTIVE",
                        )
                    )
                )
                if active_product_ids != product_ids:
                    raise ValueError("One or more products do not exist or are inactive.")

                subtotal = [item.quantity * item.selling_price for item in items]
                total_amount = sum(subtotal, Decimal("0.00"))
                if total_amount > Decimal("9999999999.99"):
                    raise ValueError("Total amount exceeds the maximum allowed value.")
                # Create a new sale record
                sale_record = SalesRecord(
                    shop_id=shop_id,
                    sale_date=datetime.now(timezone.utc),
                    total_amount=total_amount,
                )
                self._db.add(sale_record)
                self._db.flush()  # Ensure sale_id is generated before adding sale items

                sale_items = []
                for item, subtotal in zip(items, subtotal, strict=True):
                    sale_items.append(
                        SaleItem(
                            sale_id=sale_record.sale_id,
                            product_id=item.product_id,
                            quantity=item.quantity,
                            selling_price=item.selling_price,
                            subtotal=subtotal,
                        )
                    )
                self._db.add_all(sale_items)

                inventory = PostgreInventoryRepository(self._db)

                for item in sorted(items, key=lambda line: line.product_id):
                    inventory.stage_stock_adjustment(
                        shop_id=shop_id,
                        product_id=item.product_id,
                        user_id=user_id,
                        adjustment_type="decrease",
                        quantity=item.quantity,
                        reason=f"Sale recorded for sale_id {sale_record.sale_id}",
                    )

                    self._db.flush()  # Ensure adjustments are staged before committing

                response = SalesRecordResponse(
                    sale_id=sale_record.sale_id,
                    shop_id=shop_id,
                    sale_date=sale_record.sale_date,
                    created_at=sale_record.created_at,
                    total_amount=sale_record.total_amount,
                    items=[
                        SalesItemResponse(
                            sale_item_id=sale_item.sale_item_id,
                            product_id=sale_item.product_id,
                            quantity=sale_item.quantity,
                            selling_price=sale_item.selling_price,
                            subtotal=sale_item.subtotal,
                        )
                        for sale_item in sale_items
                    ],
                )

            return response

    def list_sales(
                    self,
                    shop_id: UUID,
                    *,
                    start_date: datetime | None = None,
                    end_date: datetime | None = None,
                    sort_order: Literal["asc", "desc"] = "desc",
                    limit: int = 50,
                    offset: int = 0,
            ) -> list[SaleSummaryRecord]:
        item_count = func.count(SaleItem.sale_item_id).label("item_count")
        stmt = (
            select(SalesRecord, item_count)
            .outerjoin(SaleItem, SaleItem.sale_id == SalesRecord.sale_id)
            .where(SalesRecord.shop_id == shop_id)
            .group_by(SalesRecord.sale_id)
        )
        if start_date is not None:
            stmt = stmt.where(SalesRecord.sale_date >= start_date)
        if end_date is not None:
            stmt = stmt.where(SalesRecord.sale_date <= end_date)

        if sort_order == 'asc':
            stmt = stmt.order_by(asc(SalesRecord.sale_date), asc(SalesRecord.sale_id))
        else:
            stmt = stmt.order_by(desc(SalesRecord.sale_date), desc(SalesRecord.sale_id))
        stmt = stmt.limit(limit).offset(offset)
        rows = self._db.execute(stmt).all()

        return [
            SaleSummaryRecord(
                sale_id = sale.sale_id,
                shop_id= sale.shop_id,
                sale_date = sale.sale_date,
                item_count = int (item_count or 0),
                total_amount= sale.total_amount,
                created_at= sale.created_at,
            )
            for sale, item_count in rows
        ]

    def get_sale_detail(
            self, shop_id: UUID, sale_id: int
    ) -> SaleDetailRecord | None:
        sale = self._db.scalar(
            select(SalesRecord).where(
                SalesRecord.shop_id == shop_id,
                SalesRecord.sale_id == sale_id
            )
        )
        if sale is None:
            return None

        item_rows = self._db.execute(
            select(SaleItem, Product.product_name, Product.sku)
            .outerjoin(Product, Product.product_id == SaleItem.product_id)
            .where(SaleItem.sale_id == sale.sale_id)
            .order_by(asc(SaleItem.sale_item_id))
        ).all()

        return SaleDetailRecord(
            sale_id=sale.sale_id,
            shop_id=sale.shop_id,
            sale_date=sale.sale_date,
            total_amount=sale.total_amount,
            created_at=sale.created_at,
            items=[
                SaleItemRecord(
                    sale_item_id=item.sale_item_id,
                    product_id=item.product_id,
                    product_name=product_name,
                    sku=sku,
                    quantity=item.quantity,
                    selling_price=item.selling_price,
                    subtotal=item.subtotal,
                )
                for item, product_name, sku in item_rows
            ],
        )
