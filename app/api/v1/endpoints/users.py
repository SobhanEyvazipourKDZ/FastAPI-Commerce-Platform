"""User profile and address endpoints."""
from fastapi import APIRouter, status

from app.api.deps import CurrentUser, DBSession
from app.schemas.common import Message
from app.schemas.user import (
    AddressCreate,
    AddressRead,
    AddressUpdate,
    UserRead,
    UserUpdate,
)
from app.services.user import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.patch("/me", response_model=UserRead, summary="Update your profile")
async def update_profile(
    data: UserUpdate, user: CurrentUser, session: DBSession
) -> UserRead:
    updated = await UserService(session).update_profile(user, data)
    return UserRead.model_validate(updated)


@router.get("/me/addresses", response_model=list[AddressRead], summary="List your addresses")
async def list_addresses(user: CurrentUser, session: DBSession) -> list[AddressRead]:
    addresses = await UserService(session).list_addresses(user)
    return [AddressRead.model_validate(a) for a in addresses]


@router.post(
    "/me/addresses",
    response_model=AddressRead,
    status_code=status.HTTP_201_CREATED,
    summary="Add an address",
)
async def add_address(
    data: AddressCreate, user: CurrentUser, session: DBSession
) -> AddressRead:
    address = await UserService(session).add_address(user, data)
    return AddressRead.model_validate(address)


@router.patch(
    "/me/addresses/{address_id}", response_model=AddressRead, summary="Update an address"
)
async def update_address(
    address_id: int, data: AddressUpdate, user: CurrentUser, session: DBSession
) -> AddressRead:
    address = await UserService(session).update_address(user, address_id, data)
    return AddressRead.model_validate(address)


@router.delete(
    "/me/addresses/{address_id}", response_model=Message, summary="Delete an address"
)
async def delete_address(
    address_id: int, user: CurrentUser, session: DBSession
) -> Message:
    await UserService(session).delete_address(user, address_id)
    return Message(detail="Address deleted.")
