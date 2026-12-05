"""Authentication endpoints."""
from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from app.api.deps import CurrentUser, DBSession
from app.core.rate_limit import RateLimiter
from app.schemas.auth import LoginRequest, RefreshRequest, Token
from app.schemas.user import UserCreate, UserRead
from app.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])

# Tighter limits on credential-handling endpoints to blunt brute force.
auth_rate_limit = RateLimiter(times=10, seconds=60)


@router.post(
    "/register",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new customer account",
    dependencies=[Depends(auth_rate_limit)],
)
async def register(data: UserCreate, session: DBSession) -> UserRead:
    user = await AuthService(session).register(data)
    return UserRead.model_validate(user)


@router.post(
    "/login",
    response_model=Token,
    summary="Obtain access and refresh tokens with email and password",
    dependencies=[Depends(auth_rate_limit)],
)
async def login(data: LoginRequest, session: DBSession) -> Token:
    service = AuthService(session)
    user = await service.authenticate(data.email, data.password)
    return Token(**service.issue_tokens(user))


@router.post(
    "/token",
    response_model=Token,
    summary="OAuth2 password-flow token endpoint (used by the API docs)",
    dependencies=[Depends(auth_rate_limit)],
)
async def login_form(
    form: Annotated[OAuth2PasswordRequestForm, Depends()], session: DBSession
) -> Token:
    service = AuthService(session)
    user = await service.authenticate(form.username, form.password)
    return Token(**service.issue_tokens(user))


@router.post("/refresh", response_model=Token, summary="Exchange a refresh token")
async def refresh(data: RefreshRequest, session: DBSession) -> Token:
    tokens = await AuthService(session).refresh_tokens(data.refresh_token)
    return Token(**tokens)


@router.get("/me", response_model=UserRead, summary="Current authenticated user")
async def me(user: CurrentUser) -> UserRead:
    return UserRead.model_validate(user)
