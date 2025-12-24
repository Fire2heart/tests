import bcrypt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from app.db import get_user_by_username
from app.models import UserInDB

security = HTTPBasic()


def verify_user_credentials(credentials: HTTPBasicCredentials) -> UserInDB | None:
    user = get_user_by_username(credentials.username)
    if not user:
        return None
    if not bcrypt.checkpw(
        credentials.password.encode("utf-8"),
        user.hashed_password.encode("utf-8"),
    ):
        return None
    return user


def get_current_user(
    credentials: HTTPBasicCredentials = Depends(security),
) -> UserInDB:
    user = verify_user_credentials(credentials)
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    return user
