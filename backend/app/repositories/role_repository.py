from uuid import UUID

from sqlalchemy import select

from app.models.user import Permission, Role
from app.repositories.base import BaseRepository


class RoleRepository(BaseRepository[Role]):
    def __init__(self, session) -> None:
        super().__init__(session, Role)

    async def get_by_name(self, name: str) -> Role | None:
        stmt = select(Role).where(Role.name == name)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_ids(self, ids: list[UUID]) -> list[Role]:
        if not ids:
            return []
        stmt = select(Role).where(Role.id.in_(ids))
        result = await self.session.execute(stmt)
        return list(result.scalars().all())


class PermissionRepository(BaseRepository[Permission]):
    def __init__(self, session) -> None:
        super().__init__(session, Permission)
