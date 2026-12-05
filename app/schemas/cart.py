"""Cart schemas."""
from decimal import Decimal

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class CartItemCreate(BaseModel):
    variant_id: int
    quantity: int = Field(default=1, ge=1, le=1000)


class CartItemUpdate(BaseModel):
    quantity: int = Field(ge=1, le=1000)


class CartItemRead(ORMModel):
    id: int
    variant_id: int
    quantity: int
    # Enriched by the service layer from the related variant.
    sku: str | None = None
    name: str | None = None
    unit_price: Decimal | None = None
    line_total: Decimal | None = None


class CartRead(BaseModel):
    id: int
    items: list[CartItemRead]
    total_items: int
    subtotal: Decimal
