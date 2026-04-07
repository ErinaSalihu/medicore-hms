from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class LabTestResponse(BaseModel):
    id: UUID
    name: str
    code: str
    description: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class LabResultResponse(BaseModel):
    id: UUID
    lab_test_id: UUID
    patient_id: UUID
    appointment_id: UUID | None
    result_value: str | None
    unit: str | None
    status: str
    ordered_at: datetime
    resulted_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class LabTestCreate(BaseModel):
    name: str = Field(max_length=255)
    code: str = Field(max_length=64)
    description: str | None = None


class LabResultCreate(BaseModel):
    lab_test_id: UUID
    patient_id: UUID
    appointment_id: UUID | None = None
    result_value: str | None = None
    unit: str | None = Field(default=None, max_length=64)
    status: str = Field(default="pending", max_length=40)
    ordered_at: datetime
    resulted_at: datetime | None = None
