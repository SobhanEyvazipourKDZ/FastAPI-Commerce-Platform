"""Stripe payment service: PaymentIntents and webhook processing."""
from decimal import Decimal

import stripe
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from app.core.config import settings
from app.core.exceptions import BusinessRuleError, NotFoundError, PaymentError
from app.models.enums import OrderStatus, PaymentStatus
from app.models.payment import Payment
from app.repositories.order import OrderRepository, PaymentRepository
from app.schemas.payment import PaymentIntentRead

stripe.api_key = settings.STRIPE_SECRET_KEY


def _to_minor_units(amount: Decimal) -> int:
    """Convert a decimal amount to the smallest currency unit (e.g. cents)."""
    return int((amount * 100).to_integral_value())


class PaymentService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.orders = OrderRepository(session)
        self.payments = PaymentRepository(session)

    async def create_payment_intent(self, user_id: int, order_id: int) -> PaymentIntentRead:
        order = await self.orders.get_with_items(order_id)
        if order is None or order.user_id != user_id:
            raise NotFoundError("Order not found.")
        if order.status != OrderStatus.PENDING:
            raise BusinessRuleError("This order is not awaiting payment.")

        try:
            intent = await run_in_threadpool(
                stripe.PaymentIntent.create,
                amount=_to_minor_units(order.total_amount),
                currency=order.currency,
                metadata={"order_id": str(order.id), "user_id": str(user_id)},
                automatic_payment_methods={"enabled": True},
            )
        except stripe.StripeError as exc:
            raise PaymentError(str(exc.user_message or "Stripe error.")) from exc

        payment = await self.payments.get_for_order(order.id)
        if payment is None:
            payment = Payment(
                order_id=order.id,
                amount=order.total_amount,
                currency=order.currency,
            )
            self.session.add(payment)
        payment.stripe_payment_intent_id = intent.id
        payment.status = PaymentStatus.PROCESSING
        await self.session.commit()

        return PaymentIntentRead(
            client_secret=intent.client_secret,
            payment_intent_id=intent.id,
            amount=order.total_amount,
            currency=order.currency,
            status=PaymentStatus.PROCESSING,
        )

    async def verify_webhook(self, payload: bytes, signature: str) -> stripe.Event:
        try:
            return stripe.Webhook.construct_event(
                payload, signature, settings.STRIPE_WEBHOOK_SECRET
            )
        except (ValueError, stripe.SignatureVerificationError) as exc:
            raise PaymentError("Invalid webhook signature.") from exc

    async def handle_event(self, event: stripe.Event) -> None:
        """Apply the side effects of a verified Stripe event."""
        event_type = event["type"]
        intent = event["data"]["object"]
        payment_intent_id = intent.get("id")
        if not payment_intent_id:
            return

        payment = await self.payments.get_by_intent(payment_intent_id)
        if payment is None:
            return

        if event_type == "payment_intent.succeeded":
            payment.status = PaymentStatus.SUCCEEDED
            order = await self.orders.get(payment.order_id)
            if order and order.status == OrderStatus.PENDING:
                order.status = OrderStatus.PAID
        elif event_type == "payment_intent.payment_failed":
            payment.status = PaymentStatus.FAILED
        elif event_type == "charge.refunded":
            payment.status = PaymentStatus.REFUNDED
            order = await self.orders.get(payment.order_id)
            if order:
                order.status = OrderStatus.REFUNDED

        await self.session.commit()
