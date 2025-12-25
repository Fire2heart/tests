# conftest.py

import pytest
import pytest_asyncio
import httpx
import bcrypt
from faker import Faker

from app.main import app
from app.db import fake_db
from app.models import UserInDB


def get_hashed_password(password: str):
    hashed_password = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode(
        "utf-8"
    )
    return hashed_password


@pytest_asyncio.fixture
async def client():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.fixture
def faker():
    return Faker()


@pytest.fixture
def fake_users(faker):
    users = []
    for i in range(10):
        users.append(
            {
                "id": i + 1,
                "username": faker.user_name(),
                "password": faker.password(),
                "email": faker.email(),
            }
        )
    return users


@pytest.fixture(autouse=True)
def clear_db(fake_users):
    fake_db.clear()

    for user in fake_users:
        fake_db.append(
            UserInDB(
                id=user["id"],
                username=user["username"],
                hashed_password=get_hashed_password(user["password"]),
                email=user["email"],
            )
        )

    yield
    fake_db.clear()
