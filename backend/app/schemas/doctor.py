from datetime import datetime, time
from uuid import UUID

from pydantic import BaseModel, Field


class DepartmentResponse(BaseModel):
    id: UUID
    name: str
    code: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class SpecializationResponse(BaseModel):
    id: UUID
    name: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DoctorScheduleResponse(BaseModel):
    id: UUID
    doctor_id: UUID
    day_of_week: int
    start_time: time
    end_time: time

    model_config = {"from_attributes": True}


class DoctorResponse(BaseModel):
    id: UUID
    user_id: UUID | None
    department_id: UUID
    specialization_id: UUID
    license_number: str
    display_name: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DoctorCreate(BaseModel):
    user_id: UUID | None = None
    department_id: UUID
    specialization_id: UUID
    license_number: str = Field(max_length=120)
    display_name: str = Field(max_length=255)


class DoctorScheduleCreate(BaseModel):
    day_of_week: int = Field(ge=0, le=6)
    start_time: time
    end_time: time
