"""Review repository."""
from collections.abc import Sequence

from sqlalchemy import func, select

from app.models.review import Review
from app.repositories.base import BaseRepository


class ReviewRepository(BaseRepository[Review]):
    model = Review

    async def list_for_product(
        self, product_id: int, *, offset: int, limit: int, approved_only: bool = True
    ) -> tuple[Sequence[Review], int]:
        conditions = [Review.product_id == product_id]
        if approved_only:
            conditions.append(Review.is_approved.is_(True))

        base = select(Review).where(*conditions)
        total = await self.session.scalar(
            select(func.count()).select_from(base.subquery())
        )
        stmt = base.order_by(Review.id.desc()).offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        return result.scalars().all(), int(total or 0)

    async def rating_summary(self, product_id: int) -> tuple[float, int]:
        stmt = select(
            func.coalesce(func.avg(Review.rating), 0.0),
            func.count(Review.id),
        ).where(Review.product_id == product_id, Review.is_approved.is_(True))
        result = await self.session.execute(stmt)
        avg, count = result.one()
        return round(float(avg), 2), int(count)

    async def get_user_review(self, user_id: int, product_id: int) -> Review | None:
        return await self.get_by(user_id=user_id, product_id=product_id)
