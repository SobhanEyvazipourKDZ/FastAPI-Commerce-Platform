"""Catalog endpoints for categories and products."""
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.api.deps import DBSession, StaffUser
from app.schemas.common import Message, Page
from app.schemas.product import (
    CategoryCreate,
    CategoryRead,
    CategoryUpdate,
    ProductCreate,
    ProductListItem,
    ProductRead,
    ProductUpdate,
    VariantCreate,
    VariantRead,
    VariantUpdate,
)
from app.services.product import CategoryService, ProductService

router = APIRouter(tags=["catalog"])

# --- Categories ---


@router.get("/categories", response_model=list[CategoryRead], summary="List categories")
async def list_categories(
    session: DBSession,
    page: Annotated[int, Query(ge=1)] = 1,
    size: Annotated[int, Query(ge=1, le=100)] = 50,
) -> list[CategoryRead]:
    categories = await CategoryService(session).list(offset=(page - 1) * size, limit=size)
    return [CategoryRead.model_validate(c) for c in categories]


@router.post(
    "/categories",
    response_model=CategoryRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a category (staff only)",
)
async def create_category(
    data: CategoryCreate, _: StaffUser, session: DBSession
) -> CategoryRead:
    category = await CategoryService(session).create(data)
    return CategoryRead.model_validate(category)


@router.patch(
    "/categories/{category_id}",
    response_model=CategoryRead,
    summary="Update a category (staff only)",
)
async def update_category(
    category_id: int, data: CategoryUpdate, _: StaffUser, session: DBSession
) -> CategoryRead:
    category = await CategoryService(session).update(category_id, data)
    return CategoryRead.model_validate(category)


@router.delete(
    "/categories/{category_id}", response_model=Message, summary="Delete a category (staff only)"
)
async def delete_category(category_id: int, _: StaffUser, session: DBSession) -> Message:
    await CategoryService(session).delete(category_id)
    return Message(detail="Category deleted.")


# --- Products ---


@router.get("/products", response_model=Page[ProductListItem], summary="Browse products")
async def list_products(
    session: DBSession,
    page: Annotated[int, Query(ge=1)] = 1,
    size: Annotated[int, Query(ge=1, le=100)] = 20,
    category_id: Annotated[int | None, Query()] = None,
    q: Annotated[str | None, Query(description="Search by product name")] = None,
) -> Page[ProductListItem]:
    products, total = await ProductService(session).search(
        offset=(page - 1) * size, limit=size, category_id=category_id, query=q
    )
    return Page[ProductListItem](
        items=[ProductListItem.model_validate(p) for p in products],
        total=total,
        page=page,
        size=size,
    )


@router.get("/products/{slug}", response_model=ProductRead, summary="Product detail by slug")
async def get_product(slug: str, session: DBSession) -> ProductRead:
    product = await ProductService(session).get_by_slug(slug)
    return ProductRead.model_validate(product)


@router.post(
    "/products",
    response_model=ProductRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a product with variants and images (staff only)",
)
async def create_product(
    data: ProductCreate, _: StaffUser, session: DBSession
) -> ProductRead:
    product = await ProductService(session).create(data)
    return ProductRead.model_validate(product)


@router.patch(
    "/products/{product_id}", response_model=ProductRead, summary="Update a product (staff only)"
)
async def update_product(
    product_id: int, data: ProductUpdate, _: StaffUser, session: DBSession
) -> ProductRead:
    product = await ProductService(session).update(product_id, data)
    return ProductRead.model_validate(product)


@router.delete(
    "/products/{product_id}", response_model=Message, summary="Delete a product (staff only)"
)
async def delete_product(product_id: int, _: StaffUser, session: DBSession) -> Message:
    await ProductService(session).delete(product_id)
    return Message(detail="Product deleted.")


@router.post(
    "/products/{product_id}/variants",
    response_model=VariantRead,
    status_code=status.HTTP_201_CREATED,
    summary="Add a variant to a product (staff only)",
)
async def add_variant(
    product_id: int, data: VariantCreate, _: StaffUser, session: DBSession
) -> VariantRead:
    variant = await ProductService(session).add_variant(product_id, data)
    return VariantRead.model_validate(variant)


@router.patch(
    "/variants/{variant_id}", response_model=VariantRead, summary="Update a variant (staff only)"
)
async def update_variant(
    variant_id: int, data: VariantUpdate, _: StaffUser, session: DBSession
) -> VariantRead:
    variant = await ProductService(session).update_variant(variant_id, data)
    return VariantRead.model_validate(variant)
