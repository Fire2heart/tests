# main.py

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.security import HTTPBasicCredentials
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

import bcrypt

from app.db import fake_db
from app.models import UserCreate, UserInDB, UserToShow
from app.security import get_current_user, security, verify_user_credentials

app = FastAPI()


@app.exception_handler(RequestValidationError)
async def http_exception_handler(request: Request, exc: RequestValidationError):
    error = exc.errors()[0]
    return JSONResponse(
        status_code=422,
        content={"detail": error["msg"]},  # Только сообщение об ошибке
    )


@app.post("/register")
async def register(user: UserCreate):
    for existing_user in fake_db:
        if user.username == existing_user.username or user.email == existing_user.email:
            raise HTTPException(status_code=409, detail="User already exists")
    hashed_password = bcrypt.hashpw(
        user.password.encode("utf-8"), bcrypt.gensalt()
    ).decode("utf-8")

    next_id = len(fake_db) + 1
    fake_db.append(
        UserInDB(
            id=next_id,
            username=user.username,
            email=user.email,
            hashed_password=hashed_password,
        )
    )
    return {"username": user.username, "status": "successfully registered"}


@app.get("/login")
async def login(credentials: HTTPBasicCredentials = Depends(security)):
    user = verify_user_credentials(credentials)
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    return {"username": user.username, "status": "authorized"}


@app.get("/users")
async def show_users(current_user: UserInDB = Depends(get_current_user)):
    return fake_db


@app.get("/user/{user_id}", response_model=UserToShow)
async def get_user(user_id: int):
    for user in fake_db:
        if user.id == user_id:
            return user
    raise HTTPException(status_code=404, detail="No such user")


@app.delete("/user/{user_id}")
async def delete_user(user_id: int):
    for user in fake_db:
        if user.id == user_id:
            fake_db.remove(user)
            return {"detail": f"{user.username} has been deleted"}
    raise HTTPException(status_code=404, detail="No such user")
