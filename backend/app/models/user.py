""
User models for GreenOps Copilot
"""
from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime

class Token(BaseModel):
    """JWT token model"""
    access_token: str
    token_type: str
    expires_in: int
    refresh_token: Optional[str] = None
    id_token: Optional[str] = None

class TokenData(BaseModel):
    """Token data model"""
    email: Optional[str] = None
    scopes: List[str] = []

class UserBase(BaseModel):
    """Base user model"""
    email: str
    name: Optional[str] = None
    is_active: bool = True

class UserCreate(UserBase):
    """User creation model"""
    password: str

class UserUpdate(UserBase):
    """User update model"""
    password: Optional[str] = None
    is_active: Optional[bool] = None

class UserInDB(UserBase):
    """User model stored in database"""
    id: str
    hashed_password: str
    created_at: datetime
    updated_at: datetime
    metadata: Dict[str, Any] = {}

    class Config:
        from_attributes = True

class User(UserBase):
    """User model for API responses"""
    id: str
    created_at: datetime
    updated_at: datetime
    metadata: Dict[str, Any] = {}

    class Config:
        from_attributes = True

class UserWithToken(User):
    """User model with authentication token"""
    token: Token
