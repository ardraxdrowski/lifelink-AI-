from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional
from core.roles import UserRole
from uuid import UUID


class RegisterRequest(BaseModel):
    email:    EmailStr
    phone:    Optional[str] = None
    password: str
    role:     UserRole

    @field_validator("password")
    @classmethod
    def password_strength(cls, v):
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v


class LoginRequest(BaseModel):
    email:    EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token:  str
    refresh_token: str
    token_type:    str = "bearer"
    role:          UserRole
    user_id:       str


class RefreshRequest(BaseModel):
    refresh_token: str


class UserResponse(BaseModel):
    id: UUID
    email: str
    phone: Optional[str]
    role: UserRole
    is_active: bool

    class Config:
        from_attributes = True