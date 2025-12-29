# main.py

from fastapi import Depends, FastAPI, HTTPException, Request, Response, Query
from fastapi.security import HTTPBasicCredentials
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete

from app.database.db import fake_db
from app.database.real_db import get_db
from app.database.models_db import User

from app.models import UserCreate, UserInDB, UserToShow
from app.security import get_current_user, security, verify_user_credentials

import httpx
import bcrypt

app = FastAPI()


@app.exception_handler(RequestValidationError)
async def http_exception_handler(request: Request, exc: RequestValidationError):
    error = exc.errors()[0]
    return JSONResponse(
        status_code=422,
        content={"detail": error["msg"]},  # Только сообщение об ошибке
    )


@app.post("/register")
async def register(user: UserCreate, db: AsyncSession = Depends(get_db)):
    stmt = select(User).where(
        (User.username == user.username) | (User.email == user.email)
    )
    result = await db.execute(stmt)
    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(status_code=409, detail="User already exists")

    hashed_password = bcrypt.hashpw(
        user.password.encode("utf-8"), bcrypt.gensalt()
    ).decode("utf-8")

    new_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password,
    )

    db.add(new_user)
    await db.commit()

    return {"username": user.username, "status": "successfully registered"}


@app.get("/login")
async def login(
    credentials: HTTPBasicCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
):
    user = await verify_user_credentials(credentials, db)
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    return {"username": user.username, "status": "authorized"}


@app.get("/users", response_model=list[UserToShow])
async def show_users(
    current_user: UserInDB = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User))
    users = result.scalars().all()

    if users is None:
        raise HTTPException(status_code=500, detail="Did not reach DB")

    return users


@app.get("/user/{user_id}", response_model=UserToShow)
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="No such user")

    return user


@app.delete("/user/{user_id}")
async def delete_user(user_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(delete(User).where(User.id == user_id).returning(User))
    await db.commit()

    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="No such user")

    return {"detail": f"{user.username} has been deleted"}
