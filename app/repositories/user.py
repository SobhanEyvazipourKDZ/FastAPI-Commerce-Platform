"""User and address repositories."""
from collections.abc import Sequence

from sqlalchemy import select, update

from app.models.user import Address, User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    model = User

    async def get_by_email(self, email: str) -> User | None:
        return await self.get_by(email=email.lower())


class AddressRepository(BaseRepository[Address]):
    model = Address

    async def list_for_user(self, user_id: int) -> Sequence[Address]:
        stmt = select(Address).where(Address.user_id == user_id).order_by(
            Address.is_default.desc(), Address.id.desc()
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def clear_defaults(self, user_id: int, address_type) -> None:
        """Unset the default flag on the user's other addresses of a type."""
        await self.session.execute(
            update(Address)
            .where(Address.user_id == user_id, Address.type == address_type)
            .values(is_default=False)
        )
