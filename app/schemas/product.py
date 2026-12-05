"""Catalog schemas: categories, products, variants and images."""
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel

# --- Category ---


class CategoryBase(BaseModel):
    name: str = Field(max_length=120)
    slug: str = Field(max_length=140, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    description: str | None = None
    parent_id: int | None = None


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=120)
    description: str | None = None
    parent_id: int | None = None


class CategoryRead(ORMModel):
    id: int
    name: str
    slug: str
    description: str | None
    parent_id: int | None


# --- Variant ---


class VariantBase(BaseModel):
    sku: str = Field(max_length=64)
    name: str = Field(max_length=255)
    price: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    stock: int = Field(default=0, ge=0)
    attributes: dict = Field(default_factory=dict)
    is_active: bool = True


class VariantCreate(VariantBase):
    pass


class VariantUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=255)
    price: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    stock: int | None = Field(default=None, ge=0)
    attributes: dict | None = None
    is_active: bool | None = None


class VariantRead(ORMModel):
    id: int
    product_id: int
    sku: str
    name: str
    price: Decimal
    stock: int
    attributes: dict
    is_active: bool


# --- Image ---


class ImageBase(BaseModel):
    url: str = Field(max_length=1024)
    alt_text: str | None = Field(default=None, max_length=255)
    position: int = Field(default=0, ge=0)


class ImageCreate(ImageBase):
    pass


class ImageRead(ORMModel):
    id: int
    product_id: int
    url: str
    alt_text: str | None
    position: int


# --- Product ---


class ProductBase(BaseModel):
    name: str = Field(max_length=255)
    slug: str = Field(max_length=280, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    description: str | None = None
    category_id: int | None = None
    is_active: bool = True


class ProductCreate(ProductBase):
    variants: list[VariantCreate] = Field(default_factory=list)
    images: list[ImageCreate] = Field(default_factory=list)


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=255)
    description: str | None = None
    category_id: int | None = None
    is_active: bool | None = None


class ProductRead(ORMModel):
    id: int
    name: str
    slug: str
    description: str | None
    category_id: int | None
    is_active: bool
    created_at: datetime
    variants: list[VariantRead] = []
    images: list[ImageRead] = []


class ProductListItem(ORMModel):
    id: int
    name: str
    slug: str
    category_id: int | None
    is_active: bool
