"""Payment schemas."""
from decimal import Decimal

from pydantic import BaseModel

from app.models.enums import PaymentStatus
from app.schemas.common import ORMModel


class PaymentIntentCreate(BaseModel):
    order_id: int


class PaymentIntentRead(BaseModel):
    client_secret: str
    payment_intent_id: str
    amount: Decimal
    currency: str
    status: PaymentStatus


class PaymentRead(ORMModel):
    id: int
    order_id: int
    stripe_payment_intent_id: str | None
    amount: Decimal
    currency: str
    status: PaymentStatus
