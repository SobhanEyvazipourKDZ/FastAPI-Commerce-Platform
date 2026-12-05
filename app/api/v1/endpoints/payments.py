"""Payment endpoints and the Stripe webhook receiver."""
from fastapi import APIRouter, Header, Request, status

from app.api.deps import CurrentUser, DBSession
from app.schemas.common import Message
from app.schemas.payment import PaymentIntentCreate, PaymentIntentRead
from app.services.payment import PaymentService

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post(
    "/intent",
    response_model=PaymentIntentRead,
    summary="Create a Stripe PaymentIntent for an order",
)
async def create_intent(
    data: PaymentIntentCreate, user: CurrentUser, session: DBSession
) -> PaymentIntentRead:
    return await PaymentService(session).create_payment_intent(user.id, data.order_id)


@router.post(
    "/webhook",
    response_model=Message,
    status_code=status.HTTP_200_OK,
    summary="Stripe webhook receiver",
    include_in_schema=False,
)
async def stripe_webhook(
    request: Request,
    session: DBSession,
    stripe_signature: str = Header(alias="Stripe-Signature"),
) -> Message:
    payload = await request.body()
    service = PaymentService(session)
    event = await service.verify_webhook(payload, stripe_signature)
    await service.handle_event(event)
    return Message(detail="Webhook processed.")
