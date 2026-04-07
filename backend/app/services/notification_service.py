from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenError, NotFoundError
from app.integrations.redis_client import redis_publish
from app.models.notification import Notification
from app.models.user import User
from app.repositories.audit_repository import NotificationRepository
from app.schemas.notification import NotificationCreate
from app.websockets.events import WS_EVENT_NOTIFICATION


class NotificationService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.notifications = NotificationRepository(session)

    async def create_and_publish(
        self,
        *,
        user_id: UUID,
        title: str,
        body: str,
        actor_id: UUID | None,
    ) -> Notification:
        note = Notification(
            user_id=user_id,
            title=title,
            body=body,
            is_read=False,
            created_by=actor_id,
            updated_by=actor_id,
        )
        note = await self.notifications.create(note)
        await redis_publish(
            f"user:{user_id}:notifications",
            {
                "event": WS_EVENT_NOTIFICATION,
                "id": str(note.id),
                "title": note.title,
                "body": note.body,
            },
        )
        return note

    async def create_notification(self, data: NotificationCreate, actor: User) -> Notification:
        role_names = {r.name.lower() for r in actor.roles}
        if data.user_id != actor.id and "admin" not in role_names and "staff" not in role_names:
            raise ForbiddenError("Cannot create notifications for other users")
        return await self.create_and_publish(
            user_id=data.user_id,
            title=data.title,
            body=data.body,
            actor_id=actor.id,
        )

    async def list_for_user(self, user_id: UUID, skip: int, limit: int) -> list[Notification]:
        return await self.notifications.list_for_user(user_id, skip, limit)

    async def mark_read(self, notification_id: UUID, user_id: UUID) -> Notification:
        note = await self.notifications.get(notification_id)
        if note is None or note.user_id != user_id:
            raise NotFoundError("Notification not found")
        note.is_read = True
        note.updated_by = user_id
        return await self.notifications.update(note)
