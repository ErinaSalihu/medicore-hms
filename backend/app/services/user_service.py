from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.core.security import get_password_hash
from app.models.audit import AuditLog
from app.models.user import User
from app.repositories.audit_repository import AuditRepository
from app.repositories.role_repository import RoleRepository
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserUpdate


class UserService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.users = UserRepository(session)
        self.roles = RoleRepository(session)
        self.audit = AuditRepository(session)

    async def _audit(
        self,
        *,
        actor_id: UUID | None,
        user_id: UUID | None,
        action: str,
        resource_type: str,
        resource_id: str | None,
        details: dict | None,
        ip: str | None,
    ) -> None:
        log = AuditLog(
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details,
            ip_address=ip,
            created_by=actor_id,
            updated_by=actor_id,
        )
        await self.audit.create(log)

    async def list_users(self, skip: int, limit: int) -> list[User]:
        return await self.users.list_with_roles(skip=skip, limit=limit)

    async def get_user(self, user_id: UUID) -> User:
        user = await self.users.get_with_roles(user_id)
        if user is None:
            raise NotFoundError("User not found")
        return user

    async def create_user(self, data: UserCreate, actor_id: UUID, ip: str | None) -> User:
        if await self.users.get_by_email(str(data.email)) is not None:
            raise ConflictError("Email already in use")
        user = User(
            email=str(data.email),
            password_hash=get_password_hash(data.password),
            full_name=data.full_name,
            is_active=True,
            created_by=actor_id,
            updated_by=actor_id,
        )
        user = await self.users.create(user)
        if data.role_ids:
            roles = await self.roles.list_by_ids(data.role_ids)
            for r in roles:
                user.roles.append(r)
            await self.users.update(user)
        await self._audit(
            actor_id=actor_id,
            user_id=user.id,
            action="create",
            resource_type="user",
            resource_id=str(user.id),
            details={"email": user.email},
            ip=ip,
        )
        return await self.users.get_with_roles(user.id)

    async def update_user(
        self,
        user_id: UUID,
        data: UserUpdate,
        actor_id: UUID,
        ip: str | None,
    ) -> User:
        user = await self.users.get_with_roles(user_id)
        if user is None:
            raise NotFoundError("User not found")
        if data.full_name is not None:
            user.full_name = data.full_name
        if data.is_active is not None:
            user.is_active = data.is_active
        if data.role_ids is not None:
            roles = await self.roles.list_by_ids(data.role_ids)
            user.roles.clear()
            for r in roles:
                user.roles.append(r)
        user.updated_by = actor_id
        user = await self.users.update(user)
        await self._audit(
            actor_id=actor_id,
            user_id=user.id,
            action="update",
            resource_type="user",
            resource_id=str(user.id),
            details=None,
            ip=ip,
        )
        return user

    async def delete_user(self, user_id: UUID, actor_id: UUID, ip: str | None) -> None:
        user = await self.users.get(user_id)
        if user is None:
            raise NotFoundError("User not found")
        await self.users.delete(user)
        await self._audit(
            actor_id=actor_id,
            user_id=actor_id,
            action="delete",
            resource_type="user",
            resource_id=str(user_id),
            details=None,
            ip=ip,
        )
