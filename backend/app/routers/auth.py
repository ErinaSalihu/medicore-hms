from fastapi import APIRouter, Depends, Request

from app.dependencies import get_client_ip, get_current_user, get_db
from app.models.user import User
from app.schemas.auth import (
    LoginRequest,
    LogoutRequest,
    MessageResponse,
    RefreshRequest,
    RegisterRequest,
    TokenPair,
)
from app.services.auth_service import AuthService
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/auth", tags=["auth"])


async def get_auth_service(db: AsyncSession = Depends(get_db)) -> AuthService:
    return AuthService(db)


@router.post("/register", response_model=TokenPair)
async def register(
    body: RegisterRequest,
    request: Request,
    svc: AuthService = Depends(get_auth_service),
) -> TokenPair:
    return await svc.register(body, get_client_ip(request))


@router.post("/login", response_model=TokenPair)
async def login(
    body: LoginRequest,
    request: Request,
    svc: AuthService = Depends(get_auth_service),
) -> TokenPair:
    return await svc.login(body, get_client_ip(request))


@router.post("/refresh", response_model=TokenPair)
async def refresh_token(
    body: RefreshRequest,
    request: Request,
    svc: AuthService = Depends(get_auth_service),
) -> TokenPair:
    return await svc.refresh(body.refresh_token, get_client_ip(request))


@router.post("/logout", response_model=MessageResponse)
async def logout(
    body: LogoutRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    svc: AuthService = Depends(get_auth_service),
) -> MessageResponse:
    await svc.logout(current_user.id, body.refresh_token, get_client_ip(request))
    return MessageResponse(message="Logged out")
