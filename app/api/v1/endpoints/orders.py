"""Order endpoints."""
from typing import Annotated

from fastapi import APIRouter, Query, status

from app.api.deps import CurrentUser, DBSession, StaffUser
from app.models.enums import UserRole
from app.schemas.common import Page
from app.schemas.order import OrderCreate, OrderRead, OrderStatusUpdate
from app.services.order import OrderService
from app.tasks.orders import notify_status_change, send_order_confirmation

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post(
    "",
    response_model=OrderRead,
    status_code=status.HTTP_201_CREATED,
    summary="Check out the current cart into an order",
)
async def create_order(
    data: OrderCreate, user: CurrentUser, session: DBSession
) -> OrderRead:
    order = await OrderService(session).checkout(user.id, data)
    send_order_confirmation.delay(
        email=user.email, order_id=order.id, total=str(order.total_amount)
    )
    return OrderRead.model_validate(order)


@router.get("", response_model=Page[OrderRead], summary="List your orders")
async def list_orders(
    user: CurrentUser,
    session: DBSession,
    page: Annotated[int, Query(ge=1)] = 1,
    size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> Page[OrderRead]:
    orders, total = await OrderService(session).list_for_user(
        user.id, offset=(page - 1) * size, limit=size
    )
    return Page[OrderRead](
        items=[OrderRead.model_validate(o) for o in orders],
        total=total,
        page=page,
        size=size,
    )


@router.get("/{order_id}", response_model=OrderRead, summary="Order detail")
async def get_order(order_id: int, user: CurrentUser, session: DBSession) -> OrderRead:
    is_staff = user.role in (UserRole.STAFF, UserRole.ADMIN)
    order = await OrderService(session).get_for_user(
        user.id, order_id, is_staff=is_staff
    )
    return OrderRead.model_validate(order)


@router.patch(
    "/{order_id}/status",
    response_model=OrderRead,
    summary="Update order status (staff only)",
)
async def update_order_status(
    order_id: int, data: OrderStatusUpdate, staff: StaffUser, session: DBSession
) -> OrderRead:
    service = OrderService(session)
    order = await service.update_status(order_id, data.status)
    # Fetch the owner's email to notify them of the change.
    owner = await session.get(type(staff), order.user_id)
    if owner is not None:
        notify_status_change.delay(
            email=owner.email, order_id=order.id, status=order.status.value
        )
    return OrderRead.model_validate(order)
