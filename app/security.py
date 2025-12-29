import bcrypt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database.models_db import User
from app.database.real_db import get_db

security = HTTPBasic()


async def verify_user_credentials(
    credentials: HTTPBasicCredentials, db: AsyncSession = Depends(get_db)
) -> User | None:
    stmt = select(User).where((User.username == credentials.username))
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        return None

    if not bcrypt.checkpw(
        credentials.password.encode("utf-8"),
        user.hashed_password.encode("utf-8"),
    ):
        return None
    return user


async def get_current_user(
    credentials: HTTPBasicCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User:
    user = await verify_user_credentials(credentials, db)
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    return user
