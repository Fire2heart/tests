# models.py

from pydantic import BaseModel, EmailStr, ConfigDict


class UserCreate(BaseModel):
    username: str
    password: str
    email: EmailStr


class UserInDB(BaseModel):
    id: int
    username: str
    hashed_password: str
    email: EmailStr


class UserToShow(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: EmailStr
