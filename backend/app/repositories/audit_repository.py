from uuid import UUID

from sqlalchemy import select

from app.models.audit import AuditLog
from app.models.notification import Notification
from app.repositories.base import BaseRepository


class AuditRepository(BaseRepository[AuditLog]):
    def __init__(self, session) -> None:
        super().__init__(session, AuditLog)


class NotificationRepository(BaseRepository[Notification]):
    def __init__(self, session) -> None:
        super().__init__(session, Notification)

    async def list_for_user(self, user_id: UUID, skip: int, limit: int) -> list[Notification]:
        stmt = (
            select(Notification)
            .where(Notification.user_id == user_id)
            .order_by(Notification.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
