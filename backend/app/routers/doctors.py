from uuid import UUID

from fastapi import APIRouter, Depends, Request

from app.dependencies import get_client_ip, get_db, role_checker
from app.models.user import User
from app.schemas.doctor import (
    DepartmentResponse,
    DoctorCreate,
    DoctorResponse,
    DoctorScheduleCreate,
    DoctorScheduleResponse,
    SpecializationResponse,
)
from app.services.doctor_service import DoctorService
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/doctors", tags=["doctors"])


async def get_doctor_service(db: AsyncSession = Depends(get_db)) -> DoctorService:
    return DoctorService(db)


@router.get("/departments", response_model=list[DepartmentResponse])
async def list_departments(
    _: User = Depends(role_checker("admin", "staff", "doctor")),
    svc: DoctorService = Depends(get_doctor_service),
) -> list[DepartmentResponse]:
    rows = await svc.list_departments()
    return [DepartmentResponse.model_validate(r) for r in rows]


@router.get("/specializations", response_model=list[SpecializationResponse])
async def list_specializations(
    _: User = Depends(role_checker("admin", "staff", "doctor")),
    svc: DoctorService = Depends(get_doctor_service),
) -> list[SpecializationResponse]:
    rows = await svc.list_specializations()
    return [SpecializationResponse.model_validate(r) for r in rows]


@router.get("", response_model=list[DoctorResponse])
async def list_doctors(
    department_id: UUID | None = None,
    _: User = Depends(role_checker("admin", "staff", "doctor")),
    svc: DoctorService = Depends(get_doctor_service),
) -> list[DoctorResponse]:
    rows = await svc.list_doctors(department_id)
    return [DoctorResponse.model_validate(r) for r in rows]


@router.get("/{doctor_id}", response_model=DoctorResponse)
async def get_doctor(
    doctor_id: UUID,
    _: User = Depends(role_checker("admin", "staff", "doctor")),
    svc: DoctorService = Depends(get_doctor_service),
) -> DoctorResponse:
    d = await svc.get_doctor(doctor_id)
    return DoctorResponse.model_validate(d)


@router.post("", response_model=DoctorResponse)
async def create_doctor(
    body: DoctorCreate,
    request: Request,
    current_user: User = Depends(role_checker("admin")),
    svc: DoctorService = Depends(get_doctor_service),
) -> DoctorResponse:
    d = await svc.create_doctor(body, current_user.id, get_client_ip(request))
    return DoctorResponse.model_validate(d)


@router.get("/{doctor_id}/schedules", response_model=list[DoctorScheduleResponse])
async def list_schedules(
    doctor_id: UUID,
    _: User = Depends(role_checker("admin", "staff", "doctor")),
    svc: DoctorService = Depends(get_doctor_service),
) -> list[DoctorScheduleResponse]:
    rows = await svc.list_schedules(doctor_id)
    return [DoctorScheduleResponse.model_validate(r) for r in rows]


@router.post("/{doctor_id}/schedules", response_model=DoctorScheduleResponse)
async def add_schedule(
    doctor_id: UUID,
    body: DoctorScheduleCreate,
    request: Request,
    current_user: User = Depends(role_checker("admin", "staff")),
    svc: DoctorService = Depends(get_doctor_service),
) -> DoctorScheduleResponse:
    s = await svc.add_schedule(doctor_id, body, current_user.id, get_client_ip(request))
    return DoctorScheduleResponse.model_validate(s)
