"""Product review endpoints."""
from typing import Annotated

from fastapi import APIRouter, Query, status

from app.api.deps import CurrentUser, DBSession
from app.models.enums import UserRole
from app.schemas.common import Message, Page
from app.schemas.review import (
    ProductRatingSummary,
    ReviewCreate,
    ReviewRead,
    ReviewUpdate,
)
from app.services.review import ReviewService

router = APIRouter(tags=["reviews"])


@router.get(
    "/products/{product_id}/reviews",
    response_model=Page[ReviewRead],
    summary="List reviews for a product",
)
async def list_reviews(
    product_id: int,
    session: DBSession,
    page: Annotated[int, Query(ge=1)] = 1,
    size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> Page[ReviewRead]:
    reviews, total = await ReviewService(session).list_for_product(
        product_id, offset=(page - 1) * size, limit=size
    )
    return Page[ReviewRead](
        items=[ReviewRead.model_validate(r) for r in reviews],
        total=total,
        page=page,
        size=size,
    )


@router.get(
    "/products/{product_id}/reviews/summary",
    response_model=ProductRatingSummary,
    summary="Average rating and review count",
)
async def review_summary(product_id: int, session: DBSession) -> ProductRatingSummary:
    return await ReviewService(session).summary(product_id)


@router.post(
    "/reviews",
    response_model=ReviewRead,
    status_code=status.HTTP_201_CREATED,
    summary="Write a review",
)
async def create_review(
    data: ReviewCreate, user: CurrentUser, session: DBSession
) -> ReviewRead:
    review = await ReviewService(session).create(user.id, data)
    return ReviewRead.model_validate(review)


@router.patch("/reviews/{review_id}", response_model=ReviewRead, summary="Edit your review")
async def update_review(
    review_id: int, data: ReviewUpdate, user: CurrentUser, session: DBSession
) -> ReviewRead:
    review = await ReviewService(session).update(user.id, review_id, data)
    return ReviewRead.model_validate(review)


@router.delete("/reviews/{review_id}", response_model=Message, summary="Delete your review")
async def delete_review(
    review_id: int, user: CurrentUser, session: DBSession
) -> Message:
    is_staff = user.role in (UserRole.STAFF, UserRole.ADMIN)
    await ReviewService(session).delete(user.id, review_id, is_staff=is_staff)
    return Message(detail="Review deleted.")
