from pydantic import BaseModel,EmailStr,ConfigDict,Field
from datetime import datetime
from typing import Annotated
from enum import Enum

class UserRole(str,Enum):
    USER = "user"
    ADMIN = "admin"

class UserBase(BaseModel):
    name:str = Field(..., min_length=2, max_length=50)
    email:EmailStr

class UserCreate(UserBase):
    password:str=Field(..., min_length=8, description="Password must be at least 8 characters long")
    role:UserRole = UserRole.USER  #default value user 

class UserOut(UserBase):
    id:int
    is_active:bool
    is_verified:bool
    role:UserRole
    created_at:datetime
    # converts models to pydantic form
    model_config=ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token:str
    refresh_token:str
    token_type:str="bearer"


class RefreshTokenCreate(BaseModel):
    refresh_token:str

class RefreshTokenData(BaseModel):
    user_id:int

class ResetPasswordSchema(BaseModel):
    email: EmailStr
    new_password: str
    confirm_password: str

class ChangePasswordSchema(BaseModel):
    old_password:str
    new_password:str
    confirm_password:str