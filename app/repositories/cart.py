"""Cart repositories."""
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.cart import Cart, CartItem
from app.models.product import ProductVariant
from app.repositories.base import BaseRepository


class CartRepository(BaseRepository[Cart]):
    model = Cart

    async def get_for_user(self, user_id: int) -> Cart | None:
        stmt = (
            select(Cart)
            .where(Cart.user_id == user_id)
            .options(
                selectinload(Cart.items)
                .selectinload(CartItem.variant)
                .selectinload(ProductVariant.product)
            )
            # Force eager loads to refresh instances already in the identity
            # map, so a cart read after a write reflects the latest items.
            .execution_options(populate_existing=True)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_or_create_for_user(self, user_id: int) -> Cart:
        cart = await self.get_for_user(user_id)
        if cart is None:
            cart = Cart(user_id=user_id)
            self.session.add(cart)
            await self.session.flush()
            await self.session.refresh(cart, attribute_names=["items"])
        return cart


class CartItemRepository(BaseRepository[CartItem]):
    model = CartItem

    async def get_in_cart(self, cart_id: int, variant_id: int) -> CartItem | None:
        return await self.get_by(cart_id=cart_id, variant_id=variant_id)
