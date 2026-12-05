"""Product review service."""
from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AlreadyExistsError, NotFoundError, PermissionDeniedError
from app.models.review import Review
from app.repositories.product import ProductRepository
from app.repositories.review import ReviewRepository
from app.schemas.review import ProductRatingSummary, ReviewCreate, ReviewUpdate


class ReviewService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.reviews = ReviewRepository(session)
        self.products = ProductRepository(session)

    async def create(self, user_id: int, data: ReviewCreate) -> Review:
        if await self.products.get(data.product_id) is None:
            raise NotFoundError("Product not found.")
        if await self.reviews.get_user_review(user_id, data.product_id):
            raise AlreadyExistsError("You have already reviewed this product.")
        review = await self.reviews.create(user_id=user_id, **data.model_dump())
        await self.session.commit()
        await self.session.refresh(review)
        return review

    async def list_for_product(
        self, product_id: int, *, offset: int, limit: int
    ) -> tuple[Sequence[Review], int]:
        return await self.reviews.list_for_product(product_id, offset=offset, limit=limit)

    async def summary(self, product_id: int) -> ProductRatingSummary:
        average, count = await self.reviews.rating_summary(product_id)
        return ProductRatingSummary(
            product_id=product_id, average_rating=average, review_count=count
        )

    async def _get_owned(self, user_id: int, review_id: int) -> Review:
        review = await self.reviews.get(review_id)
        if review is None:
            raise NotFoundError("Review not found.")
        if review.user_id != user_id:
            raise PermissionDeniedError("This review belongs to another user.")
        return review

    async def update(self, user_id: int, review_id: int, data: ReviewUpdate) -> Review:
        review = await self._get_owned(user_id, review_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(review, field, value)
        await self.session.commit()
        await self.session.refresh(review)
        return review

    async def delete(self, user_id: int, review_id: int, *, is_staff: bool = False) -> None:
        review = await self.reviews.get(review_id)
        if review is None:
            raise NotFoundError("Review not found.")
        if review.user_id != user_id and not is_staff:
            raise PermissionDeniedError("This review belongs to another user.")
        await self.reviews.delete(review)
        await self.session.commit()
