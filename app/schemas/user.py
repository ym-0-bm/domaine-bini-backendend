"""
app/schemas/user.py
Schémas Pydantic pour les utilisateurs
"""

from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
from datetime import datetime
from enum import Enum


class UserRole(str, Enum):
    CLIENT = "CLIENT"
    PDG = "PDG"
    COORDINATOR = "COORDINATOR"
    ADMIN_FINANCIAL = "ADMIN_FINANCIAL"
    SITE_MANAGER = "SITE_MANAGER"
    STAFF = "STAFF"
    COMMERCIAL = "COMMERCIAL"
    QUALITY = "QUALITY"
    TECHNICAL = "TECHNICAL"
    CALL_CENTER = "CALL_CENTER"


class OAuthProvider(str, Enum):
    GOOGLE = "google"
    FACEBOOK = "facebook"


# Base schemas
class UserBase(BaseModel):
    email: EmailStr
    firstName: str = Field(..., min_length=2, max_length=50, alias="first_name")
    lastName: str = Field(..., min_length=2, max_length=50, alias="last_name")
    phone: Optional[str] = Field(None, pattern=r"^\+?[1-9]\d{1,14}$")

    class Config:
        populate_by_name = True


# Create schemas
class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=100)

    @validator("password")
    def validate_password(cls, v):
        if not any(char.isdigit() for char in v):
            raise ValueError("Le mot de passe doit contenir au moins un chiffre")
        if not any(char.isupper() for char in v):
            raise ValueError("Le mot de passe doit contenir au moins une majuscule")
        if not any(char.islower() for char in v):
            raise ValueError("Le mot de passe doit contenir au moins une minuscule")
        return v


# Update schemas
class UserUpdate(BaseModel):
    firstName: Optional[str] = Field(None, min_length=2, max_length=50, alias="first_name")
    lastName: Optional[str] = Field(None, min_length=2, max_length=50, alias="last_name")
    phone: Optional[str] = Field(None, pattern=r"^\+?[1-9]\d{1,14}$")
    avatar: Optional[str] = None

    class Config:
        populate_by_name = True


# Response schemas
class UserResponse(BaseModel):
    id: str
    email: EmailStr
    firstName: str = Field(..., alias="first_name")
    lastName: str = Field(..., alias="last_name")
    phone: Optional[str] = None
    avatar: Optional[str] = None
    role: UserRole
    isActive: bool = Field(..., alias="is_active")
    isVerified: bool = Field(..., alias="is_verified")
    createdAt: datetime = Field(..., alias="created_at")

    class Config:
        populate_by_name = True
        from_attributes = True


# Token schemas
class Token(BaseModel):
    accessToken: str = Field(..., alias="access_token")
    refreshToken: str = Field(..., alias="refresh_token")
    tokenType: str = Field(default="bearer", alias="token_type")
    user: UserResponse

    class Config:
        populate_by_name = True


class TokenRefresh(BaseModel):
    refreshToken: str = Field(..., alias="refresh_token")

    class Config:
        populate_by_name = True


class TokenPayload(BaseModel):
    sub: str
    email: str
    exp: datetime


# Password schemas
class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordReset(BaseModel):
    token: str
    newPassword: str = Field(..., min_length=8, max_length=100, alias="new_password")

    @validator("newPassword")
    def validate_password(cls, v):
        if not any(char.isdigit() for char in v):
            raise ValueError("Le mot de passe doit contenir au moins un chiffre")
        if not any(char.isupper() for char in v):
            raise ValueError("Le mot de passe doit contenir au moins une majuscule")
        return v

    class Config:
        populate_by_name = True


class PasswordChange(BaseModel):
    currentPassword: str = Field(..., alias="current_password")
    newPassword: str = Field(..., min_length=8, max_length=100, alias="new_password")

    class Config:
        populate_by_name = True