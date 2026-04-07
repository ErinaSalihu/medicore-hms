from uuid import UUID

from fastapi import APIRouter, Depends

from app.dependencies import get_current_user, get_db
from app.models.user import User
from app.schemas.notification import NotificationCreate, NotificationResponse
from app.services.notification_service import NotificationService
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/notifications", tags=["notifications"])


async def get_notification_service(db: AsyncSession = Depends(get_db)) -> NotificationService:
    return NotificationService(db)


@router.get("", response_model=list[NotificationResponse])
async def list_notifications(
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    svc: NotificationService = Depends(get_notification_service),
) -> list[NotificationResponse]:
    rows = await svc.list_for_user(current_user.id, skip, limit)
    return [NotificationResponse.model_validate(r) for r in rows]


@router.post("", response_model=NotificationResponse)
async def create_notification(
    body: NotificationCreate,
    current_user: User = Depends(get_current_user),
    svc: NotificationService = Depends(get_notification_service),
) -> NotificationResponse:
    n = await svc.create_notification(body, current_user)
    return NotificationResponse.model_validate(n)


@router.post("/{notification_id}/read", response_model=NotificationResponse)
async def mark_read(
    notification_id: UUID,
    current_user: User = Depends(get_current_user),
    svc: NotificationService = Depends(get_notification_service),
) -> NotificationResponse:
    n = await svc.mark_read(notification_id, current_user.id)
    return NotificationResponse.model_validate(n)
