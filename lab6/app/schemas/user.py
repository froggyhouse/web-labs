import re
from datetime import datetime
from pydantic import BaseModel, Field, EmailStr, field_validator

class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    email: EmailStr
    age: int = Field(..., ge=18, le=120)
    password: str = Field(..., min_length=8, max_length=72)

    @field_validator("name")
    @classmethod
    def name_valid(cls, v: str) -> str:
        v = v.strip()
        if re.search(r"\d", v):
            raise ValueError("Имя не должно содержать цифр")
        return v

    @field_validator("password")
    @classmethod
    def password_strong(cls, v: str) -> str:
        if not re.search(r"[A-Z]", v): raise ValueError("Пароль должен содержать заглавную букву")
        if not re.search(r"[a-z]", v): raise ValueError("Пароль должен содержать строчную букву")
        if not re.search(r"\d", v): raise ValueError("Пароль должен содержать цифру")
        return v

class UserUpdate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    email: EmailStr
    age: int = Field(..., ge=18, le=120)

class UserResponse(BaseModel):
    model_config = {"from_attributes": True}
    id: int
    name: str
    email: str
    age: int
    is_active: bool
    created_at: datetime