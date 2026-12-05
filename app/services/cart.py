"""Shopping cart service."""
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import BusinessRuleError, NotFoundError
from app.models.cart import Cart
from app.repositories.cart import CartItemRepository, CartRepository
from app.repositories.product import VariantRepository
from app.schemas.cart import CartItemCreate, CartItemRead, CartItemUpdate, CartRead


class CartService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.carts = CartRepository(session)
        self.items = CartItemRepository(session)
        self.variants = VariantRepository(session)

    async def get_cart(self, user_id: int) -> CartRead:
        cart = await self.carts.get_or_create_for_user(user_id)
        return self._serialize(cart)

    async def add_item(self, user_id: int, data: CartItemCreate) -> CartRead:
        variant = await self.variants.get(data.variant_id)
        if variant is None or not variant.is_active:
            raise NotFoundError("Product variant not found.")

        cart = await self.carts.get_or_create_for_user(user_id)
        existing = await self.items.get_in_cart(cart.id, data.variant_id)
        desired_qty = (existing.quantity if existing else 0) + data.quantity
        if desired_qty > variant.stock:
            raise BusinessRuleError(
                f"Only {variant.stock} unit(s) of this variant are available."
            )

        if existing:
            existing.quantity = desired_qty
        else:
            await self.items.create(
                cart_id=cart.id, variant_id=data.variant_id, quantity=data.quantity
            )
        await self.session.commit()
        return await self.get_cart(user_id)

    async def update_item(
        self, user_id: int, item_id: int, data: CartItemUpdate
    ) -> CartRead:
        cart = await self.carts.get_or_create_for_user(user_id)
        item = await self.items.get(item_id)
        if item is None or item.cart_id != cart.id:
            raise NotFoundError("Cart item not found.")

        variant = await self.variants.get(item.variant_id)
        if variant and data.quantity > variant.stock:
            raise BusinessRuleError(
                f"Only {variant.stock} unit(s) of this variant are available."
            )
        item.quantity = data.quantity
        await self.session.commit()
        return await self.get_cart(user_id)

    async def remove_item(self, user_id: int, item_id: int) -> CartRead:
        cart = await self.carts.get_or_create_for_user(user_id)
        item = await self.items.get(item_id)
        if item is None or item.cart_id != cart.id:
            raise NotFoundError("Cart item not found.")
        await self.items.delete(item)
        await self.session.commit()
        return await self.get_cart(user_id)

    async def clear(self, user_id: int) -> None:
        cart = await self.carts.get_for_user(user_id)
        if cart is None:
            return
        for item in list(cart.items):
            await self.session.delete(item)
        await self.session.commit()

    @staticmethod
    def _serialize(cart: Cart) -> CartRead:
        items: list[CartItemRead] = []
        subtotal = Decimal("0.00")
        for item in cart.items:
            variant = item.variant
            unit_price = variant.price if variant else Decimal("0.00")
            line_total = unit_price * item.quantity
            subtotal += line_total
            items.append(
                CartItemRead(
                    id=item.id,
                    variant_id=item.variant_id,
                    quantity=item.quantity,
                    sku=variant.sku if variant else None,
                    name=variant.name if variant else None,
                    unit_price=unit_price,
                    line_total=line_total,
                )
            )
        return CartRead(
            id=cart.id,
            items=items,
            total_items=sum(i.quantity for i in cart.items),
            subtotal=subtotal,
        )
