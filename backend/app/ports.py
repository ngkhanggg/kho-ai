from app.schema import SalesItemRequest, SalesRecordResponse

import uuid
from datetime import datetime, timezone
from typing import Protocol
from pydantic import BaseModel
from typing import Literal
from decimal import Decimal

class UserRecord(BaseModel):
    user_id: uuid.UUID
    shop_id: uuid.UUID
    full_name: str
    email: str
    password_hash: str
    created_at: datetime
    last_login_at: datetime | None = None

class UserRepositoryProtocol(Protocol):
    def get_by_email(self, email: str) -> UserRecord | None: ...
    def create_user_with_shop(
        self, full_name: str, shop_name: str, email: str, password_hash: str
    ) -> UserRecord: ...

class InMemoryUserRepository:
    def __init__(self) -> None:
        self._users_by_email: dict[str, UserRecord] = {}

    def get_by_email(self, email: str) -> UserRecord | None:
        return self._users_by_email.get(email.strip().lower())

    def create_user_with_shop(
        self, full_name: str, shop_name: str, email: str, password_hash: str
    ) -> UserRecord:
        normalized = email.strip().lower()
        if normalized in self._users_by_email:
            raise ValueError("Duplicate email")
        record = UserRecord(
            user_id=uuid.uuid4(),
            shop_id=uuid.uuid4(),
            full_name=full_name.strip(),
            email=normalized,
            password_hash=password_hash,
            created_at=datetime.now(timezone.utc),
            last_login_at=None,
        )
        self._users_by_email[normalized] = record
        return record
class InventoryRecord(BaseModel):
        product_id: uuid.UUID
        shop_id: uuid.UUID
        stock_quantity: int
        updated_at: datetime

class InventoryAdjustmentRecord(BaseModel):
    adjustment_id:uuid.UUID
    product_id: uuid.UUID
    shop_id: uuid.UUID
    user_id: uuid.UUID | None = None
    user_name: str | None = None
    product_name: str | None = None
    sku: str | None = None
    adjustment_type: Literal["increase", "decrease", "set"]
    previous_quantity: int
    quantity_change: int
    new_quantity: int
    reason: str
    created_at: datetime

class InventoryRepositoryProtocol(Protocol):
    def list_by_shop(self, shop_id: uuid.UUID) -> list[InventoryRecord]: ...
    def get_by_product(
        self, shop_id: uuid.UUID, product_id: uuid.UUID
    ) -> InventoryRecord | None: ...
    def adjust_stock(
        self,
        shop_id: uuid.UUID,
        product_id: uuid.UUID,
        user_id: uuid.UUID,
        adjustment_type: Literal["increase", "decrease", "set"],
        quantity: int,
        reason: str,
    ) -> InventoryAdjustmentRecord: ...
    def list_adjustments(
        self,
        shop_id: uuid.UUID,
        product_id: uuid.UUID,
        *,
        adjustment_type: Literal["increase", "decrease", "set"] | None = None,
        search: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        sort_order: Literal["asc", "desc"] = "desc",
        limit: int = 50,
        offset: int = 0,
    ) -> list[InventoryAdjustmentRecord] | None: ...
    def list_shop_adjustments(
        self,
        shop_id: uuid.UUID,
        *,
        product_id: uuid.UUID | None = None,
        adjustment_type: Literal["increase", "decrease", "set"] | None = None,
        search: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        sort_order: Literal["asc", "desc"] = "desc",
        limit: int = 50,
        offset: int = 0,
    ) -> list[InventoryAdjustmentRecord]: ...

class InMemoryInventoryRepository:
    def __init__(self) -> None:
        self._items: dict[tuple[uuid.UUID, uuid.UUID],InventoryRecord] = {}
        self._adjustments: dict[tuple[uuid.UUID, uuid.UUID], list[InventoryAdjustmentRecord]] = {}

    def seed_product(self, shop_id: uuid.UUID, product_id: uuid.UUID, stock_quantity: int=0) -> InventoryRecord:
        if stock_quantity < 0:
            raise ValueError("Please enter a valid non-negative quantity.")
        now = datetime.now(timezone.utc)
        record = InventoryRecord(
            product_id=product_id,
            shop_id=shop_id,
            stock_quantity=stock_quantity,
            updated_at=now
        )
        self._items[(shop_id, product_id)] = record
        self._adjustments.setdefault((shop_id,product_id), [])
        return record
    
    def list_by_shop(self,shop_id: uuid.UUID) -> list[InventoryRecord]:
        return[
            item for (item_shop_id, _), item in self._items.items()
            if item_shop_id == shop_id
        ]
    def get_by_product(self,shop_id:uuid.UUID, product_id:uuid.UUID) -> InventoryRecord | None:
        return self._items.get((shop_id, product_id))
    def adjust_stock (
            self,
            shop_id: uuid.UUID,
            product_id: uuid.UUID,
            user_id: uuid.UUID,
            adjustment_type: Literal["increase", "decrease", "set"],
            quantity: int,
            reason: str
    ) -> InventoryAdjustmentRecord:
        item = self._items.get((shop_id,product_id))
        if item is None:
            raise KeyError('Product could not be found.')
        previous_quantity = item.stock_quantity
        if adjustment_type == "increase":
            new_quantity = previous_quantity + quantity
        elif adjustment_type == "decrease":
            new_quantity = previous_quantity - quantity
        else:
            new_quantity = quantity
        if new_quantity < 0:
            raise ValueError('Stock quantity cannot be negative')
        now = datetime.now(timezone.utc)
        updated_item = item.model_copy(update={"stock_quantity": new_quantity, "updated_at":now})
        self._items[(shop_id, product_id)] = updated_item

        adjustment = InventoryAdjustmentRecord(
            adjustment_id=uuid.uuid4(),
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
        self._adjustments.setdefault((shop_id, product_id), []).insert(0, adjustment)
        return adjustment
    @staticmethod
    def _filter_entries(
        entries: list[InventoryAdjustmentRecord],
        *,
        adjustment_type: Literal["increase", "decrease", "set"] | None = None,
        search: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        sort_order: Literal["asc", "desc"] = "desc",
        limit: int = 50,
        offset: int = 0,
    ) -> list[InventoryAdjustmentRecord]:
        filtered = list(entries)
        if adjustment_type is not None:
            filtered = [e for e in filtered if e.adjustment_type == adjustment_type]
        if start_date is not None:
            filtered = [e for e in filtered if e.created_at >= start_date]
        if end_date is not None:
            filtered = [e for e in filtered if e.created_at <= end_date]
        if search and search.strip():
            needle = search.strip().lower()
            filtered = [
                e
                for e in filtered
                if needle in e.reason.lower()
                or (e.product_name and needle in e.product_name.lower())
                or (e.sku and needle in e.sku.lower())
            ]
        filtered.sort(key=lambda e:(e.created_at, str(e.adjustment_id)), reverse=(sort_order == "desc"))
        return filtered[offset : offset + limit]
    
    def list_adjustments(
       self,
        shop_id: uuid.UUID,
        product_id: uuid.UUID,
        *,
        adjustment_type: Literal["increase", "decrease", "set"] | None = None,
        search: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        sort_order: Literal["asc", "desc"] = "desc",
        limit: int = 50,
        offset: int = 0,
    ) -> list[InventoryAdjustmentRecord] | None:
        if (shop_id, product_id) not in self._items:
            return None
        return list(self._filter_entries(
            self._adjustments.get((shop_id, product_id), []),
            adjustment_type=adjustment_type,
            search=search,
            start_date=start_date,
            end_date=end_date,
            sort_order=sort_order,
            limit=limit,
            offset=offset,
        ))
    def list_shop_adjustments(
        self,
        shop_id: uuid.UUID,
        *,
        product_id: uuid.UUID | None = None,
        adjustment_type: Literal["increase", "decrease", "set"] | None = None,
        search: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        sort_order: Literal["asc", "desc"] = "desc",
        limit: int = 50,
        offset: int = 0,
    ) -> list[InventoryAdjustmentRecord]:
        entries: list[InventoryAdjustmentRecord] = []
        for (entry_shop_id, entry_product_id), product_entries in self._adjustments.items():
            if entry_shop_id != shop_id:
                continue
            if product_id is not None and entry_product_id != product_id:
                continue
            entries.extend(product_entries)
        return self._filter_entries(
            entries,
            adjustment_type=adjustment_type,
            search=search,
            start_date=start_date,
            end_date=end_date,
            sort_order=sort_order,
            limit=limit,
            offset=offset,
        )
class SaleSummaryRecord(BaseModel):
    sale_id: int
    shop_id: uuid.UUID
    sale_date: datetime
    item_count: int
    total_amount: Decimal
    created_at:datetime

class SaleItemRecord(BaseModel):
    sale_item_id:int
    product_id: uuid.UUID
    product_name:str | None = None
    sku: str | None = None
    quantity: int
    selling_price: Decimal
    subtotal: Decimal

class SaleDetailRecord(BaseModel):
    sale_id: int
    shop_id: uuid.UUID
    sale_date: datetime
    total_amount: Decimal
    created_at:datetime
    items: list[SaleItemRecord]

class SalesRepositoryProtocol(Protocol):
    def list_sales(
            self,
            shop_id: uuid.UUID,
            *,
            start_date: datetime | None = None,
            end_date: datetime | None = None,
            sort_order: Literal["asc", "desc"] = "desc",
            limit: int = 50,
            offset: int = 0,
    ) -> list[SaleSummaryRecord]: ...

    def get_sale_detail(
            self, shop_id: uuid.UUID, sale_id : int
    ) -> SaleDetailRecord | None: ...

class InMemorySalesRepository:
    def __init__(self) -> None:
        self._sales: dict[tuple[uuid.UUID, int], SaleDetailRecord] = {}

    def seed_sale(self, sale: SaleDetailRecord) -> SaleDetailRecord:
        self._sales[(sale.shop_id, sale.sale_id)] = sale
        return sale

    @staticmethod
    def _normalize_sale_date(date: datetime) -> datetime:
        if date.tzinfo is None or date.tzinfo.utcoffset(date) is None:
            return date.replace(tzinfo=timezone.utc)
        return date.astimezone(timezone.utc)

    def list_sales(
                self,
                shop_id: uuid.UUID,
                *,
                start_date: datetime | None = None,
                end_date: datetime | None = None,
                sort_order: Literal["asc", "desc"] = "desc",
                limit: int = 50,
                offset: int = 0,
        ) -> list[SaleSummaryRecord]:
            entries = [
                sale for (sale_shop_id, _), sale in self._sales.items()
                if sale_shop_id == shop_id
            ]
            if start_date is not None:
                norm_start= self._normalize_sale_date(start_date)
                entries= [
                    s for s in entries if self._normalize_sale_date(s.sale_date) >= norm_start
                ]
            if end_date is not None:
                norm_end = self._normalize_sale_date(end_date)
                entries = [
                    s for s in entries if self._normalize_sale_date(s.sale_date) <= norm_end
                ]
            entries.sort(
                key = lambda s :  (self._normalize_sale_date(s.sale_date), s.sale_id),
                reverse = (sort_order == "desc")
            )
            page = entries[offset : offset + limit]
            return[
                SaleSummaryRecord(
                    sale_id = s.sale_id,
                    shop_id= s.shop_id,
                    sale_date = s.sale_date,
                    item_count = len(s.items),
                    total_amount= s.total_amount,
                    created_at= s.created_at,
                )
                for s in page
            ]
    def get_sale_detail(
            self, shop_id : uuid.UUID, sale_id: int
    ) -> SaleDetailRecord | None:
        return self._sales.get((shop_id,sale_id))

