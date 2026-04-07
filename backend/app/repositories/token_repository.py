from datetime import datetime
from uuid import UUID

from sqlalchemy import select

from app.models.token import RefreshToken
from app.repositories.base import BaseRepository


class TokenRepository(BaseRepository[RefreshToken]):
    def __init__(self, session) -> None:
        super().__init__(session, RefreshToken)

    async def list_active_for_user(self, user_id: UUID) -> list[RefreshToken]:
        stmt = select(RefreshToken).where(
            RefreshToken.user_id == user_id,
            RefreshToken.revoked_at.is_(None),
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def list_expired_before(self, before: datetime) -> list[RefreshToken]:
        stmt = select(RefreshToken).where(RefreshToken.expires_at < before)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
