from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class PermissionBrief(BaseModel):
    id: UUID
    code: str

    model_config = {"from_attributes": True}


class RoleBrief(BaseModel):
    id: UUID
    name: str
    permissions: list[PermissionBrief] = []

    model_config = {"from_attributes": True}


class UserResponse(BaseModel):
    id: UUID
    email: EmailStr
    full_name: str
    is_active: bool
    roles: list[RoleBrief] = []
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str = Field(min_length=1, max_length=255)
    role_ids: list[UUID] = []


class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, max_length=255)
    is_active: bool | None = None
    role_ids: list[UUID] | None = None
