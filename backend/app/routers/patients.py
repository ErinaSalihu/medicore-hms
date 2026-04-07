from uuid import UUID

from fastapi import APIRouter, Depends, Request

from app.dependencies import get_client_ip, get_current_user, get_db, role_checker
from app.models.user import User
from app.schemas.patient import PatientCreate, PatientResponse, PatientUpdate
from app.services.patient_service import PatientService
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/patients", tags=["patients"])


async def get_patient_service(db: AsyncSession = Depends(get_db)) -> PatientService:
    return PatientService(db)


@router.get("", response_model=list[PatientResponse])
async def list_patients(
    skip: int = 0,
    limit: int = 50,
    q: str | None = None,
    _: User = Depends(role_checker("admin", "staff", "doctor")),
    svc: PatientService = Depends(get_patient_service),
) -> list[PatientResponse]:
    rows = await svc.list_patients(skip, limit, q)
    return [PatientResponse.model_validate(r) for r in rows]


@router.get("/{patient_id}", response_model=PatientResponse)
async def get_patient(
    patient_id: UUID,
    _: User = Depends(role_checker("admin", "staff", "doctor")),
    svc: PatientService = Depends(get_patient_service),
) -> PatientResponse:
    p = await svc.get_patient(patient_id)
    return PatientResponse.model_validate(p)


@router.post("", response_model=PatientResponse)
async def create_patient(
    body: PatientCreate,
    request: Request,
    current_user: User = Depends(role_checker("admin", "staff")),
    svc: PatientService = Depends(get_patient_service),
) -> PatientResponse:
    p = await svc.create_patient(body, current_user.id, get_client_ip(request))
    return PatientResponse.model_validate(p)


@router.patch("/{patient_id}", response_model=PatientResponse)
async def update_patient(
    patient_id: UUID,
    body: PatientUpdate,
    request: Request,
    current_user: User = Depends(role_checker("admin", "staff")),
    svc: PatientService = Depends(get_patient_service),
) -> PatientResponse:
    p = await svc.update_patient(patient_id, body, current_user.id, get_client_ip(request))
    return PatientResponse.model_validate(p)


@router.delete("/{patient_id}")
async def delete_patient(
    patient_id: UUID,
    request: Request,
    current_user: User = Depends(role_checker("admin")),
    svc: PatientService = Depends(get_patient_service),
) -> dict[str, str]:
    await svc.delete_patient(patient_id, current_user.id, get_client_ip(request))
    return {"status": "deleted"}
