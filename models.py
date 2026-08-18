from enum import Enum
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

class Role(str, Enum):
    ADMIN = "admin"
    USER = "user"

class User(BaseModel):
    id: str
    username: str
    email: str
    full_name: Optional[str] = None
    role: Role = Role.USER
    is_active: bool = True
    hashed_password: str

    class Config:
        from_attributes = True

class Resource(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    owner_id: str
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    class Config:
        from_attributes = True