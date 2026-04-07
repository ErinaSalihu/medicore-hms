from uuid import UUID

from fastapi import APIRouter, Depends, Request

from app.dependencies import get_client_ip, get_current_user, get_db, role_checker
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.services.user_service import UserService
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/users", tags=["users"])


async def get_user_service(db: AsyncSession = Depends(get_db)) -> UserService:
    return UserService(db)


@router.get("", response_model=list[UserResponse])
async def list_users(
    skip: int = 0,
    limit: int = 50,
    _: User = Depends(role_checker("admin")),
    svc: UserService = Depends(get_user_service),
) -> list[UserResponse]:
    users = await svc.list_users(skip, limit)
    return [UserResponse.model_validate(u) for u in users]


@router.get("/me", response_model=UserResponse)
async def me(current_user: User = Depends(get_current_user)) -> UserResponse:
    return UserResponse.model_validate(current_user)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: UUID,
    _: User = Depends(role_checker("admin", "staff")),
    svc: UserService = Depends(get_user_service),
) -> UserResponse:
    user = await svc.get_user(user_id)
    return UserResponse.model_validate(user)


@router.post("", response_model=UserResponse)
async def create_user(
    body: UserCreate,
    request: Request,
    current_user: User = Depends(role_checker("admin")),
    svc: UserService = Depends(get_user_service),
) -> UserResponse:
    user = await svc.create_user(body, current_user.id, get_client_ip(request))
    return UserResponse.model_validate(user)


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: UUID,
    body: UserUpdate,
    request: Request,
    current_user: User = Depends(role_checker("admin")),
    svc: UserService = Depends(get_user_service),
) -> UserResponse:
    user = await svc.update_user(user_id, body, current_user.id, get_client_ip(request))
    return UserResponse.model_validate(user)


@router.delete("/{user_id}")
async def delete_user(
    user_id: UUID,
    request: Request,
    current_user: User = Depends(role_checker("admin")),
    svc: UserService = Depends(get_user_service),
) -> dict[str, str]:
    await svc.delete_user(user_id, current_user.id, get_client_ip(request))
    return {"status": "deleted"}
