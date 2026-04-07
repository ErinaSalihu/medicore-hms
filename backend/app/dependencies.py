from collections.abc import AsyncGenerator, Callable
from typing import Any
from uuid import UUID

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import decode_token
from app.database import AsyncSessionLocal
from app.models.user import User
from app.repositories.user_repository import UserRepository

security_scheme = HTTPBearer(auto_error=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    if credentials is None:
        raise UnauthorizedError()
    token = credentials.credentials
    try:
        payload = decode_token(token)
    except Exception as exc:
        raise UnauthorizedError("Invalid token") from exc
    if payload.get("type") != "access":
        raise UnauthorizedError("Invalid token type")
    try:
        user_id = UUID(str(payload["sub"]))
    except (ValueError, KeyError) as exc:
        raise UnauthorizedError("Invalid subject") from exc
    repo = UserRepository(db)
    user = await repo.get_with_roles(user_id)
    if user is None or not user.is_active:
        raise UnauthorizedError()
    return user


def role_checker(*allowed_roles: str) -> Callable[..., Any]:
    allowed = {r.lower() for r in allowed_roles}

    async def _checker(user: User = Depends(get_current_user)) -> User:
        user_roles = {r.name.lower() for r in user.roles}
        if "admin" in user_roles:
            return user
        if not allowed.intersection(user_roles):
            raise ForbiddenError("Role not permitted for this resource")
        return user

    return _checker


def get_client_ip(request: Request) -> str | None:
    if request.client is None:
        return None
    return request.client.host
