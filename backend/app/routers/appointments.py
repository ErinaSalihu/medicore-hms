from uuid import UUID

from fastapi import APIRouter, Depends, Request

from app.dependencies import get_client_ip, get_db, role_checker
from app.models.user import User
from app.schemas.appointment import AppointmentCreate, AppointmentResponse, AppointmentUpdate
from app.services.appointment_service import AppointmentService
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/appointments", tags=["appointments"])


async def get_appointment_service(db: AsyncSession = Depends(get_db)) -> AppointmentService:
    return AppointmentService(db)


@router.get("", response_model=list[AppointmentResponse])
async def list_appointments(
    skip: int = 0,
    limit: int = 50,
    _: User = Depends(role_checker("admin", "staff", "doctor")),
    svc: AppointmentService = Depends(get_appointment_service),
) -> list[AppointmentResponse]:
    rows = await svc.list_appointments(skip, limit)
    return [AppointmentResponse.model_validate(r) for r in rows]


@router.get("/{appointment_id}", response_model=AppointmentResponse)
async def get_appointment(
    appointment_id: UUID,
    _: User = Depends(role_checker("admin", "staff", "doctor")),
    svc: AppointmentService = Depends(get_appointment_service),
) -> AppointmentResponse:
    a = await svc.get_appointment(appointment_id)
    return AppointmentResponse.model_validate(a)


@router.post("", response_model=AppointmentResponse)
async def create_appointment(
    body: AppointmentCreate,
    request: Request,
    current_user: User = Depends(role_checker("admin", "staff", "doctor")),
    svc: AppointmentService = Depends(get_appointment_service),
) -> AppointmentResponse:
    a = await svc.create_appointment(body, current_user.id, get_client_ip(request))
    return AppointmentResponse.model_validate(a)


@router.patch("/{appointment_id}", response_model=AppointmentResponse)
async def update_appointment(
    appointment_id: UUID,
    body: AppointmentUpdate,
    request: Request,
    current_user: User = Depends(role_checker("admin", "staff", "doctor")),
    svc: AppointmentService = Depends(get_appointment_service),
) -> AppointmentResponse:
    a = await svc.update_appointment(appointment_id, body, current_user.id, get_client_ip(request))
    return AppointmentResponse.model_validate(a)


@router.delete("/{appointment_id}")
async def delete_appointment(
    appointment_id: UUID,
    request: Request,
    current_user: User = Depends(role_checker("admin", "staff")),
    svc: AppointmentService = Depends(get_appointment_service),
) -> dict[str, str]:
    await svc.delete_appointment(appointment_id, current_user.id, get_client_ip(request))
    return {"status": "deleted"}
