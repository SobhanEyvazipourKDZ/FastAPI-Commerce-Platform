"""Order lifecycle service, including checkout."""
from collections.abc import Sequence
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import BusinessRuleError, NotFoundError, PermissionDeniedError
from app.models.enums import OrderStatus
from app.models.order import Order, OrderItem
from app.repositories.cart import CartRepository
from app.repositories.order import OrderRepository
from app.repositories.product import VariantRepository
from app.repositories.user import AddressRepository
from app.schemas.order import OrderCreate


# Status transitions that staff are allowed to perform manually.
ALLOWED_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.PENDING: {OrderStatus.PAID, OrderStatus.CANCELLED},
    OrderStatus.PAID: {OrderStatus.PROCESSING, OrderStatus.REFUNDED, OrderStatus.CANCELLED},
    OrderStatus.PROCESSING: {OrderStatus.SHIPPED, OrderStatus.CANCELLED},
    OrderStatus.SHIPPED: {OrderStatus.DELIVERED},
    OrderStatus.DELIVERED: set(),
    OrderStatus.CANCELLED: set(),
    OrderStatus.REFUNDED: set(),
}


class OrderService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.orders = OrderRepository(session)
        self.carts = CartRepository(session)
        self.variants = VariantRepository(session)
        self.addresses = AddressRepository(session)

    async def _resolve_shipping_address(self, user_id: int, data: OrderCreate) -> dict:
        if data.shipping_address_id is not None:
            address = await self.addresses.get(data.shipping_address_id)
            if address is None or address.user_id != user_id:
                raise NotFoundError("Shipping address not found.")
            return {
                "recipient_name": address.recipient_name,
                "line1": address.line1,
                "line2": address.line2,
                "city": address.city,
                "state": address.state,
                "postal_code": address.postal_code,
                "country": address.country,
            }
        return data.shipping_address.model_dump(mode="json")

    async def checkout(self, user_id: int, data: OrderCreate) -> Order:
        cart = await self.carts.get_for_user(user_id)
        if cart is None or not cart.items:
            raise BusinessRuleError("Your cart is empty.")

        shipping = await self._resolve_shipping_address(user_id, data)

        order = Order(
            user_id=user_id,
            status=OrderStatus.PENDING,
            total_amount=Decimal("0.00"),
            currency=settings.STRIPE_CURRENCY,
            shipping_address=shipping,
        )

        total = Decimal("0.00")
        order_items: list[OrderItem] = []
        for item in cart.items:
            # The cart eagerly loads variant->product, so the product name is
            # available without an extra query.
            cart_variant = item.variant
            product_name = (
                cart_variant.product.name
                if cart_variant and cart_variant.product
                else (cart_variant.name if cart_variant else "Unknown")
            )

            # Lock the variant row to prevent overselling under concurrency.
            locked = await self.variants.get_for_update(item.variant_id)
            if locked is None or not locked.is_active:
                raise BusinessRuleError("A product in your cart is no longer available.")
            if item.quantity > locked.stock:
                raise BusinessRuleError(
                    f"Insufficient stock for {locked.name}. Available: {locked.stock}."
                )
            locked.stock -= item.quantity
            total += locked.price * item.quantity
            order_items.append(
                OrderItem(
                    variant_id=locked.id,
                    product_name=product_name,
                    sku=locked.sku,
                    unit_price=locked.price,
                    quantity=item.quantity,
                )
            )

        # Attach items while the order is still transient (no PK yet), so the
        # collection is set in memory rather than lazily loaded from the DB.
        order.items = order_items
        order.total_amount = total
        self.session.add(order)

        # Empty the cart now that its contents have become an order.
        for item in list(cart.items):
            await self.session.delete(item)

        await self.session.commit()
        return await self.orders.get_with_items(order.id)

    async def get_for_user(self, user_id: int, order_id: int, *, is_staff: bool) -> Order:
        order = await self.orders.get_with_items(order_id)
        if order is None:
            raise NotFoundError("Order not found.")
        if order.user_id != user_id and not is_staff:
            raise PermissionDeniedError("This order belongs to another user.")
        return order

    async def list_for_user(
        self, user_id: int, *, offset: int, limit: int
    ) -> tuple[Sequence[Order], int]:
        return await self.orders.list_for_user(user_id, offset=offset, limit=limit)

    async def update_status(self, order_id: int, new_status: OrderStatus) -> Order:
        order = await self.orders.get_with_items(order_id)
        if order is None:
            raise NotFoundError("Order not found.")
        if new_status not in ALLOWED_TRANSITIONS[order.status]:
            raise BusinessRuleError(
                f"Cannot move an order from {order.status.value} to {new_status.value}."
            )
        order.status = new_status
        await self.session.commit()
        return await self.orders.get_with_items(order.id)

    async def mark_paid(self, order_id: int) -> Order | None:
        """Called from the payment webhook once funds are captured."""
        order = await self.orders.get(order_id)
        if order is None:
            return None
        if order.status == OrderStatus.PENDING:
            order.status = OrderStatus.PAID
            await self.session.commit()
        return order
