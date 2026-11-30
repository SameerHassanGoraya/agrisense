from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    farm_id: str | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_at: datetime
    user_id: str
    farm_id: str
    role: str


class CurrentUserResponse(BaseModel):
    id: str
    email: EmailStr
    full_name: str
    farm_id: str
    role: str


class FarmRecordCreate(BaseModel):
    record_type: str = Field(min_length=1, max_length=60)
    notes: str = Field(default="", max_length=2000)


class FarmRecordResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    farm_id: str
    record_type: str
    notes: str
    created_by: str
    created_at: datetime
