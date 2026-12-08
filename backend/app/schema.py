from decimal import Decimal
import re
import uuid
from datetime import datetime
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    BeforeValidator,
    EmailStr,
    Field,
    PlainSerializer,
    StringConstraints,
    ValidatorFunctionWrapHandler,
    WrapValidator,
    field_validator,
    model_validator,
)


def _validate_and_normalize_email(value: object, handler: ValidatorFunctionWrapHandler) -> str:
    email = handler(value)
    normalized = email.strip().lower()
    if normalized != email:
        # Lowercasing Unicode can increase the byte length of the stored address.
        handler(normalized)
    return normalized


BoundedEmail = Annotated[
    EmailStr,
    StringConstraints(max_length=254),
    WrapValidator(_validate_and_normalize_email),
]


_PRODUCT_ID_PATTERN = r"^[1-9][0-9]{0,18}$"
_ProductIdText = Annotated[str, StringConstraints(pattern=_PRODUCT_ID_PATTERN)]


def _parse_product_id(value: object) -> object:
    if isinstance(value, str):
        if re.fullmatch(_PRODUCT_ID_PATTERN, value) is None:
            raise ValueError("Product ID must be a positive decimal string.")
        return int(value)
    return value


# JSON uses strings so JavaScript can round-trip the full PostgreSQL BIGINT range.
ProductId = Annotated[
    int,
    Field(strict=True, gt=0, le=9223372036854775807),
    BeforeValidator(_parse_product_id, json_schema_input_type=_ProductIdText),
    PlainSerializer(str, return_type=_ProductIdText, when_used="json"),
]


class RegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=4, max_length=100)
    email: BoundedEmail
    shop_name:str = Field(...,max_length=100)
    password: str = Field(...,min_length=8, max_length=100)
    confirm_password: str= Field(...,min_length=8, max_length=100)

    @field_validator("full_name","shop_name")
    @classmethod
    def validate_non_blank(cls, v:str) -> str:
        cleaned=v.strip()
        if not cleaned:
            raise ValueError("Field cannot be blank")
        return cleaned

    @model_validator(mode="after")
    def password_match(self) -> "RegisterRequest":
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self

class RegisterResponse(BaseModel):
    user_id: uuid.UUID
    shop_id: uuid.UUID
    full_name:str
    email:EmailStr
    created_at: datetime
    message: str = "Account registering successful"


class LoginRequest(BaseModel):
    email: BoundedEmail
    password: str = Field(..., min_length=8, max_length=100)


class LoginResponse(BaseModel):
    expires_in: int
    message: str = "Login successful"


class SessionResponse(BaseModel):
    user_id: uuid.UUID
    shop_id: uuid.UUID
    email: str
    expires_at: datetime

class StockAdjustmentRequest(BaseModel):
    adjustment_type: Literal["increase","decrease","set"]
    quantity: int = Field(..., ge=0)
    reason: str = Field(...,min_length=1,max_length=255)

    @field_validator("reason")
    @classmethod
    def validate_reason_not_blank(cls, v:str) -> str:
            cleaned=v.strip()
            if not cleaned:
                raise ValueError("Field cannot be blank")
            return cleaned
    @model_validator(mode="after")
    def validate_positve(self) -> "StockAdjustmentRequest":
        if self.adjustment_type in ("increase","decrease") and self.quantity <= 0:
            raise ValueError("Quantity must be greater than 0 for increase or decrease")
        return self

class InventoryItemResponse(BaseModel):
    product_id: ProductId
    shop_id: uuid.UUID
    stock_quantity: int
    updated_at: datetime

class InventoryAdjustmentResponse(BaseModel):
    adjustment_id:uuid.UUID
    product_id: ProductId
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

class CreateProductRequest(BaseModel):
    product_name: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)
    ]
    sku: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
    ]
    product_category: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
    ]
    description: str | None = None
    unit_price: Decimal = Field(ge=0, max_digits=12, decimal_places=2)

class UpdateProductRequest(BaseModel):
    product_name: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)
    ] | None = None
    sku: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
    ] | None = None
    product_category: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
    ] | None = None
    description: str | None = None
    unit_price: Decimal | None = Field(
        default=None, ge=0, max_digits=12, decimal_places=2
    )

    @field_validator("product_name", "sku", "product_category", "unit_price")
    @classmethod
    def reject_explicit_null(cls, value):
        if value is None:
            raise ValueError("This field cannot be null.")
        return value

class SaleSummaryResponse(BaseModel):
    sale_id: int
    shop_id: uuid.UUID
    sale_date: datetime
    item_count: int
    total_amount: Decimal
    created_at:datetime

class SaleItemResponse(BaseModel):
    sale_item_id:int
    product_id: ProductId
    product_name:str | None = None
    sku: str | None = None
    quantity: int
    selling_price: Decimal
    subtotal: Decimal

class SaleDetailResponse(BaseModel):
    sale_id: int
    shop_id: uuid.UUID
    sale_date: datetime
    total_amount: Decimal
    created_at:datetime
    items: list[SaleItemResponse]
    
class SalesItemRequest(BaseModel):
    product_id: ProductId
    quantity: int = Field(..., gt=0)
    selling_price: Decimal = Field(..., ge=0, max_digits=12, decimal_places=2)

class SalesRecordRequest(BaseModel):
    items: list[SalesItemRequest] = Field(min_length=1)

class SalesItemResponse(SalesItemRequest):
    sale_item_id: int
    subtotal: Decimal

class SalesRecordResponse(BaseModel):
    sale_id: int
    shop_id: uuid.UUID
    sale_date: datetime
    created_at: datetime
    total_amount: Decimal
    items: list[SalesItemResponse]
