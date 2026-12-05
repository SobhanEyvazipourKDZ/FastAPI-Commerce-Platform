"""Shared FastAPI dependencies."""
from typing import Annotated

import jwt
from fastapi import Depends, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import AuthenticationError, PermissionDeniedError
from app.core.security import decode_token
from app.models.enums import UserRole
from app.models.user import User
from app.repositories.user import UserRepository

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/token", auto_error=False)

DBSession = Annotated[AsyncSession, Depends(get_db)]


async def get_current_user(
    request: Request,
    session: DBSession,
    token: Annotated[str | None, Depends(oauth2_scheme)],
) -> User:
    if not token:
        raise AuthenticationError("Not authenticated.")
    try:
        payload = decode_token(token, expected_type="access")
    except jwt.PyJWTError as exc:
        raise AuthenticationError("Invalid or expired token.") from exc

    user = await UserRepository(session).get(int(payload["sub"]))
    if user is None or not user.is_active:
        raise AuthenticationError("User not found or disabled.")

    # Expose the user id for the rate limiter and downstream logging.
    request.state.user_id = user.id
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


async def get_current_staff(user: CurrentUser) -> User:
    if user.role not in (UserRole.STAFF, UserRole.ADMIN):
        raise PermissionDeniedError("Staff privileges required.")
    return user


async def get_current_admin(user: CurrentUser) -> User:
    if user.role != UserRole.ADMIN:
        raise PermissionDeniedError("Administrator privileges required.")
    return user


StaffUser = Annotated[User, Depends(get_current_staff)]
AdminUser = Annotated[User, Depends(get_current_admin)]
