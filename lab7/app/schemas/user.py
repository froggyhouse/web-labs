import re
from datetime import datetime
from pydantic import BaseModel, Field, EmailStr, field_validator

class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    email: EmailStr
    age: int = Field(..., ge=18, le=120)

    @field_validator("name")
    @classmethod
    def name_valid(cls, v: str) -> str:
        v = v.strip()
        if re.search(r"\d", v):
            raise ValueError("Имя не должно содержать цифр")
        return v

class UserUpdate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    email: EmailStr
    age: int = Field(..., ge=18, le=120)

class UserUpdateWithVersion(UserUpdate):
    version: int = Field(..., ge=1, description="Ожидаемая версия записи")

class UserResponse(BaseModel):
    model_config = {"from_attributes": True}
    id: int
    name: str
    email: str
    age: int
    is_active: bool
    created_at: datetime
    version: int