from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, Field


class MedicationResponse(BaseModel):
    id: UUID
    name: str
    generic_name: str | None
    strength: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PrescriptionResponse(BaseModel):
    id: UUID
    medical_record_id: UUID
    medication_id: UUID
    dosage: str
    frequency: str
    duration_days: int | None

    model_config = {"from_attributes": True}


class MedicalRecordResponse(BaseModel):
    id: UUID
    patient_id: UUID
    doctor_id: UUID
    visit_date: date
    chief_complaint: str | None
    diagnosis: str | None
    notes: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class MedicalRecordCreate(BaseModel):
    patient_id: UUID
    doctor_id: UUID
    visit_date: date
    chief_complaint: str | None = None
    diagnosis: str | None = None
    notes: str | None = None


class PrescriptionCreate(BaseModel):
    medication_id: UUID
    dosage: str = Field(max_length=255)
    frequency: str = Field(max_length=255)
    duration_days: int | None = Field(default=None, ge=1)


class MedicationCreate(BaseModel):
    name: str = Field(max_length=255)
    generic_name: str | None = Field(default=None, max_length=255)
    strength: str | None = Field(default=None, max_length=120)
