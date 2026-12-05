"""User profile and address management."""
from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, PermissionDeniedError
from app.models.user import Address, User
from app.repositories.user import AddressRepository, UserRepository
from app.schemas.user import AddressCreate, AddressUpdate, UserUpdate


class UserService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.users = UserRepository(session)
        self.addresses = AddressRepository(session)

    async def update_profile(self, user: User, data: UserUpdate) -> User:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(user, field, value)
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def list_addresses(self, user: User) -> Sequence[Address]:
        return await self.addresses.list_for_user(user.id)

    async def add_address(self, user: User, data: AddressCreate) -> Address:
        if data.is_default:
            await self.addresses.clear_defaults(user.id, data.type)
        address = await self.addresses.create(user_id=user.id, **data.model_dump())
        await self.session.commit()
        await self.session.refresh(address)
        return address

    async def _get_owned_address(self, user: User, address_id: int) -> Address:
        address = await self.addresses.get(address_id)
        if address is None:
            raise NotFoundError("Address not found.")
        if address.user_id != user.id:
            raise PermissionDeniedError("This address belongs to another user.")
        return address

    async def update_address(
        self, user: User, address_id: int, data: AddressUpdate
    ) -> Address:
        address = await self._get_owned_address(user, address_id)
        payload = data.model_dump(exclude_unset=True)
        if payload.get("is_default"):
            await self.addresses.clear_defaults(user.id, payload.get("type", address.type))
        for field, value in payload.items():
            setattr(address, field, value)
        await self.session.commit()
        await self.session.refresh(address)
        return address

    async def delete_address(self, user: User, address_id: int) -> None:
        address = await self._get_owned_address(user, address_id)
        await self.addresses.delete(address)
        await self.session.commit()
