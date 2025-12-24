# models.py

from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    username: str
    password: str
    email: EmailStr


class UserInDB(BaseModel):
    username: str
    hashed_password: str
    email: EmailStr
