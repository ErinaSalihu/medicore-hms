from uuid import UUID

from fastapi import APIRouter, Depends, Request

from app.dependencies import get_client_ip, get_db, role_checker
from app.models.user import User
from app.schemas.medical_record import (
    MedicalRecordCreate,
    MedicalRecordResponse,
    MedicationCreate,
    MedicationResponse,
    PrescriptionCreate,
    PrescriptionResponse,
)
from app.services.medical_record_service import MedicalRecordService
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/medical-records", tags=["medical-records"])


async def get_medical_record_service(db: AsyncSession = Depends(get_db)) -> MedicalRecordService:
    return MedicalRecordService(db)


@router.post("/medications", response_model=MedicationResponse)
async def create_medication(
    body: MedicationCreate,
    request: Request,
    current_user: User = Depends(role_checker("admin", "staff")),
    svc: MedicalRecordService = Depends(get_medical_record_service),
) -> MedicationResponse:
    m = await svc.create_medication(body, current_user.id, get_client_ip(request))
    return MedicationResponse.model_validate(m)


@router.get("/medications", response_model=list[MedicationResponse])
async def list_medications(
    _: User = Depends(role_checker("admin", "staff", "doctor")),
    svc: MedicalRecordService = Depends(get_medical_record_service),
) -> list[MedicationResponse]:
    rows = await svc.list_medications()
    return [MedicationResponse.model_validate(r) for r in rows]


@router.post("", response_model=MedicalRecordResponse)
async def create_record(
    body: MedicalRecordCreate,
    request: Request,
    current_user: User = Depends(role_checker("admin", "staff", "doctor")),
    svc: MedicalRecordService = Depends(get_medical_record_service),
) -> MedicalRecordResponse:
    r = await svc.create_record(body, current_user.id, get_client_ip(request))
    return MedicalRecordResponse.model_validate(r)


@router.get("/patients/{patient_id}", response_model=list[MedicalRecordResponse])
async def list_for_patient(
    patient_id: UUID,
    _: User = Depends(role_checker("admin", "staff", "doctor")),
    svc: MedicalRecordService = Depends(get_medical_record_service),
) -> list[MedicalRecordResponse]:
    rows = await svc.list_records_for_patient(patient_id)
    return [MedicalRecordResponse.model_validate(r) for r in rows]


@router.post("/{medical_record_id}/prescriptions", response_model=PrescriptionResponse)
async def add_prescription(
    medical_record_id: UUID,
    body: PrescriptionCreate,
    request: Request,
    current_user: User = Depends(role_checker("admin", "staff", "doctor")),
    svc: MedicalRecordService = Depends(get_medical_record_service),
) -> PrescriptionResponse:
    rx = await svc.add_prescription(medical_record_id, body, current_user.id, get_client_ip(request))
    return PrescriptionResponse.model_validate(rx)


@router.get("/{medical_record_id}/prescriptions", response_model=list[PrescriptionResponse])
async def list_prescriptions(
    medical_record_id: UUID,
    _: User = Depends(role_checker("admin", "staff", "doctor")),
    svc: MedicalRecordService = Depends(get_medical_record_service),
) -> list[PrescriptionResponse]:
    rows = await svc.list_prescriptions(medical_record_id)
    return [PrescriptionResponse.model_validate(r) for r in rows]
