"""Order and payment repositories."""
from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.models.order import Order
from app.models.payment import Payment
from app.repositories.base import BaseRepository


class OrderRepository(BaseRepository[Order]):
    model = Order

    async def get_with_items(self, order_id: int) -> Order | None:
        stmt = (
            select(Order)
            .where(Order.id == order_id)
            .options(selectinload(Order.items), selectinload(Order.payment))
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_for_user(
        self, user_id: int, *, offset: int, limit: int
    ) -> tuple[Sequence[Order], int]:
        base = select(Order).where(Order.user_id == user_id)
        total = await self.session.scalar(
            select(func.count()).select_from(base.subquery())
        )
        stmt = (
            base.options(selectinload(Order.items))
            .order_by(Order.id.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all(), int(total or 0)


class PaymentRepository(BaseRepository[Payment]):
    model = Payment

    async def get_by_intent(self, payment_intent_id: str) -> Payment | None:
        return await self.get_by(stripe_payment_intent_id=payment_intent_id)

    async def get_for_order(self, order_id: int) -> Payment | None:
        return await self.get_by(order_id=order_id)
