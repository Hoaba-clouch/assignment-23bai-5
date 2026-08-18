from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field
from models.models import Role

# Auth Schemas
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[Role] = None

class LoginRequest(BaseModel):
    username: str
    password: str

# User Schemas
class UserBase(BaseModel):
    username: str
    email: EmailStr
    full_name: Optional[str] = None

class UserCreate(UserBase):
    password: str
    role: Optional[Role] = Role.USER
    is_active: Optional[bool] = True

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    role: Optional[Role] = None
    is_active: Optional[bool] = None
    password: Optional[str] = None

class UserPublic(UserBase):
    id: str
    role: Role
    is_active: bool

    class Config:
        from_attributes = True

# Resource Schemas
class ResourceBase(BaseModel):
    title: str
    description: Optional[str] = None

class ResourceCreate(ResourceBase):
    owner_id: Optional[str] = None # Admin can specify owner_id, User creates for self

class ResourceUpdate(ResourceBase):
    pass

class ResourcePublic(ResourceBase):
    id: str
    owner_id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Error Schema
class HTTPError(BaseModel):
    detail: str