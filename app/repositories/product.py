"""Catalog repositories."""
from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.models.product import Category, Product, ProductVariant
from app.repositories.base import BaseRepository


class CategoryRepository(BaseRepository[Category]):
    model = Category

    async def get_by_slug(self, slug: str) -> Category | None:
        return await self.get_by(slug=slug)


class ProductRepository(BaseRepository[Product]):
    model = Product

    async def get_with_relations(self, product_id: int) -> Product | None:
        stmt = (
            select(Product)
            .where(Product.id == product_id)
            .options(selectinload(Product.variants), selectinload(Product.images))
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_slug(self, slug: str) -> Product | None:
        stmt = (
            select(Product)
            .where(Product.slug == slug)
            .options(selectinload(Product.variants), selectinload(Product.images))
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def search(
        self,
        *,
        offset: int,
        limit: int,
        category_id: int | None = None,
        query: str | None = None,
        active_only: bool = True,
    ) -> tuple[Sequence[Product], int]:
        conditions = []
        if active_only:
            conditions.append(Product.is_active.is_(True))
        if category_id is not None:
            conditions.append(Product.category_id == category_id)
        if query:
            conditions.append(Product.name.ilike(f"%{query}%"))

        base = select(Product).where(*conditions)
        total = await self.session.scalar(
            select(func.count()).select_from(base.subquery())
        )
        stmt = (
            base.options(selectinload(Product.variants), selectinload(Product.images))
            .order_by(Product.id.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all(), int(total or 0)


class VariantRepository(BaseRepository[ProductVariant]):
    model = ProductVariant

    async def get_by_sku(self, sku: str) -> ProductVariant | None:
        return await self.get_by(sku=sku)

    async def get_for_update(self, variant_id: int) -> ProductVariant | None:
        """Row-lock a variant so concurrent checkouts can't oversell stock."""
        stmt = (
            select(ProductVariant)
            .where(ProductVariant.id == variant_id)
            .with_for_update()
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
