"""User and address schemas."""
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.models.enums import AddressType, UserRole
from app.schemas.common import ORMModel


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=255)
    phone: str | None = Field(default=None, max_length=32)


class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, max_length=255)
    phone: str | None = Field(default=None, max_length=32)


class UserRead(ORMModel):
    id: int
    email: EmailStr
    full_name: str | None
    phone: str | None
    role: UserRole
    is_active: bool
    is_verified: bool
    created_at: datetime


class AddressBase(BaseModel):
    type: AddressType = AddressType.SHIPPING
    recipient_name: str = Field(max_length=255)
    line1: str = Field(max_length=255)
    line2: str | None = Field(default=None, max_length=255)
    city: str = Field(max_length=120)
    state: str | None = Field(default=None, max_length=120)
    postal_code: str = Field(max_length=32)
    country: str = Field(min_length=2, max_length=2, description="ISO 3166-1 alpha-2 code")
    is_default: bool = False


class AddressCreate(AddressBase):
    pass


class AddressUpdate(BaseModel):
    type: AddressType | None = None
    recipient_name: str | None = Field(default=None, max_length=255)
    line1: str | None = Field(default=None, max_length=255)
    line2: str | None = Field(default=None, max_length=255)
    city: str | None = Field(default=None, max_length=120)
    state: str | None = Field(default=None, max_length=120)
    postal_code: str | None = Field(default=None, max_length=32)
    country: str | None = Field(default=None, min_length=2, max_length=2)
    is_default: bool | None = None


class AddressRead(ORMModel, AddressBase):
    id: int
    user_id: int
    created_at: datetime
