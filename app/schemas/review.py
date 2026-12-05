"""Review schemas."""
from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class ReviewCreate(BaseModel):
    product_id: int
    rating: int = Field(ge=1, le=5)
    title: str | None = Field(default=None, max_length=255)
    body: str | None = None


class ReviewUpdate(BaseModel):
    rating: int | None = Field(default=None, ge=1, le=5)
    title: str | None = Field(default=None, max_length=255)
    body: str | None = None


class ReviewRead(ORMModel):
    id: int
    user_id: int
    product_id: int
    rating: int
    title: str | None
    body: str | None
    is_approved: bool
    created_at: datetime


class ProductRatingSummary(BaseModel):
    product_id: int
    average_rating: float
    review_count: int
