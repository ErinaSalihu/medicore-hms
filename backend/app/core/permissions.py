from collections.abc import Callable
from typing import Any
from uuid import UUID

from fastapi import Depends

from app.core.exceptions import ForbiddenError
from app.dependencies import get_current_user
from app.models.user import User


def require_permissions(*permission_codes: str) -> Callable[..., Any]:
    codes = set(permission_codes)

    async def checker(current_user: User = Depends(get_current_user)) -> User:
        user_codes = {p.code for p in current_user.effective_permissions}
        if not codes.issubset(user_codes):
            raise ForbiddenError("Insufficient permissions")
        return current_user

    return checker


def require_roles(*role_names: str) -> Callable[..., Any]:
    names = {n.lower() for n in role_names}

    async def checker(current_user: User = Depends(get_current_user)) -> User:
        user_roles = {r.name.lower() for r in current_user.roles}
        if not names.intersection(user_roles) and "admin" not in user_roles:
            raise ForbiddenError("Insufficient role")
        return current_user

    return checker


def is_owner_or_staff(resource_user_id: UUID | None, current_user: User) -> bool:
    if current_user.id == resource_user_id:
        return True
    role_names = {r.name.lower() for r in current_user.roles}
    return "admin" in role_names or "staff" in role_names
