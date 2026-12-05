"""Catalog service: categories and products."""
from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AlreadyExistsError, NotFoundError
from app.models.product import Category, Product, ProductImage, ProductVariant
from app.repositories.product import (
    CategoryRepository,
    ProductRepository,
    VariantRepository,
)
from app.schemas.product import (
    CategoryCreate,
    CategoryUpdate,
    ProductCreate,
    ProductUpdate,
    VariantCreate,
    VariantUpdate,
)


class CategoryService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.categories = CategoryRepository(session)

    async def create(self, data: CategoryCreate) -> Category:
        if await self.categories.get_by_slug(data.slug):
            raise AlreadyExistsError("A category with this slug already exists.")
        category = await self.categories.create(**data.model_dump())
        await self.session.commit()
        await self.session.refresh(category)
        return category

    async def list(self, *, offset: int, limit: int) -> Sequence[Category]:
        return await self.categories.list(offset=offset, limit=limit)

    async def get(self, category_id: int) -> Category:
        category = await self.categories.get(category_id)
        if category is None:
            raise NotFoundError("Category not found.")
        return category

    async def update(self, category_id: int, data: CategoryUpdate) -> Category:
        category = await self.get(category_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(category, field, value)
        await self.session.commit()
        await self.session.refresh(category)
        return category

    async def delete(self, category_id: int) -> None:
        category = await self.get(category_id)
        await self.categories.delete(category)
        await self.session.commit()


class ProductService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.products = ProductRepository(session)
        self.variants = VariantRepository(session)

    async def create(self, data: ProductCreate) -> Product:
        if await self.products.get_by_slug(data.slug):
            raise AlreadyExistsError("A product with this slug already exists.")

        product = Product(
            name=data.name,
            slug=data.slug,
            description=data.description,
            category_id=data.category_id,
            is_active=data.is_active,
        )
        product.variants = [ProductVariant(**v.model_dump()) for v in data.variants]
        product.images = [ProductImage(**i.model_dump()) for i in data.images]
        self.session.add(product)
        await self.session.commit()
        return await self.products.get_with_relations(product.id)

    async def get(self, product_id: int) -> Product:
        product = await self.products.get_with_relations(product_id)
        if product is None:
            raise NotFoundError("Product not found.")
        return product

    async def get_by_slug(self, slug: str) -> Product:
        product = await self.products.get_by_slug(slug)
        if product is None:
            raise NotFoundError("Product not found.")
        return product

    async def search(
        self,
        *,
        offset: int,
        limit: int,
        category_id: int | None,
        query: str | None,
        active_only: bool = True,
    ) -> tuple[Sequence[Product], int]:
        return await self.products.search(
            offset=offset,
            limit=limit,
            category_id=category_id,
            query=query,
            active_only=active_only,
        )

    async def update(self, product_id: int, data: ProductUpdate) -> Product:
        product = await self.get(product_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(product, field, value)
        await self.session.commit()
        return await self.products.get_with_relations(product.id)

    async def delete(self, product_id: int) -> None:
        product = await self.get(product_id)
        await self.products.delete(product)
        await self.session.commit()

    async def add_variant(self, product_id: int, data: VariantCreate) -> ProductVariant:
        await self.get(product_id)
        if await self.variants.get_by_sku(data.sku):
            raise AlreadyExistsError("A variant with this SKU already exists.")
        variant = await self.variants.create(product_id=product_id, **data.model_dump())
        await self.session.commit()
        await self.session.refresh(variant)
        return variant

    async def update_variant(
        self, variant_id: int, data: VariantUpdate
    ) -> ProductVariant:
        variant = await self.variants.get(variant_id)
        if variant is None:
            raise NotFoundError("Variant not found.")
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(variant, field, value)
        await self.session.commit()
        await self.session.refresh(variant)
        return variant
