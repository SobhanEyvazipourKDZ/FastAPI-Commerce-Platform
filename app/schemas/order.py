"""Order schemas."""
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from app.models.enums import OrderStatus
from app.schemas.common import ORMModel
from app.schemas.user import AddressBase


class OrderItemRead(ORMModel):
    id: int
    variant_id: int | None
    product_name: str
    sku: str
    unit_price: Decimal
    quantity: int


class OrderCreate(BaseModel):
    """Checkout payload. The cart contents become the order's line items."""

    shipping_address: AddressBase
    # Optionally reference a saved address instead of inlining one.
    shipping_address_id: int | None = None


class OrderRead(ORMModel):
    id: int
    user_id: int
    status: OrderStatus
    total_amount: Decimal
    currency: str
    shipping_address: dict
    items: list[OrderItemRead]
    created_at: datetime


class OrderStatusUpdate(BaseModel):
    status: OrderStatus = Field(description="New order status")
