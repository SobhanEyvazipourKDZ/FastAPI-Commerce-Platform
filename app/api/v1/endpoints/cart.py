"""Shopping cart endpoints."""
from fastapi import APIRouter, status

from app.api.deps import CurrentUser, DBSession
from app.schemas.cart import CartItemCreate, CartItemUpdate, CartRead
from app.schemas.common import Message
from app.services.cart import CartService

router = APIRouter(prefix="/cart", tags=["cart"])


@router.get("", response_model=CartRead, summary="View your cart")
async def get_cart(user: CurrentUser, session: DBSession) -> CartRead:
    return await CartService(session).get_cart(user.id)


@router.post(
    "/items",
    response_model=CartRead,
    status_code=status.HTTP_201_CREATED,
    summary="Add an item to your cart",
)
async def add_item(
    data: CartItemCreate, user: CurrentUser, session: DBSession
) -> CartRead:
    return await CartService(session).add_item(user.id, data)


@router.patch("/items/{item_id}", response_model=CartRead, summary="Change item quantity")
async def update_item(
    item_id: int, data: CartItemUpdate, user: CurrentUser, session: DBSession
) -> CartRead:
    return await CartService(session).update_item(user.id, item_id, data)


@router.delete("/items/{item_id}", response_model=CartRead, summary="Remove an item")
async def remove_item(item_id: int, user: CurrentUser, session: DBSession) -> CartRead:
    return await CartService(session).remove_item(user.id, item_id)


@router.delete("", response_model=Message, summary="Empty your cart")
async def clear_cart(user: CurrentUser, session: DBSession) -> Message:
    await CartService(session).clear(user.id)
    return Message(detail="Cart cleared.")
