# tests/integration/conftest.py

from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pytest
import pytest_asyncio
import httpx
from faker import Faker

from app.main import app
from app.database.real_db import get_db
from app.database.maintain_db import (
    create_engine,
    create_session,
    reset_db,
    Base,
)

import os
from dotenv import load_dotenv

load_dotenv()

user = os.getenv("DB_USER")
password = os.getenv("DB_PASSWORD")
host = os.getenv("DB_HOST")
port = os.getenv("DB_PORT")
name = os.getenv("DB_NAME_TEST")
DATABASE_URL = f"postgresql+asyncpg://{user}:{password}@{host}:{port}/{name}"


@pytest_asyncio.fixture
async def db_engine():
    engine = create_engine(DATABASE_URL, False)
    try:
        yield engine
    finally:
        await engine.dispose()


@pytest_asyncio.fixture
async def db_session(db_engine):
    AsyncSessionLocal = create_session(db_engine)
    async with AsyncSessionLocal() as session:
        yield session


@pytest.fixture(autouse=True)
def override_get_db(db_session):
    async def _get_db():
        yield db_session

    app.dependency_overrides[get_db] = _get_db
    yield
    app.dependency_overrides = {}


@pytest_asyncio.fixture(scope="function", autouse=True)
async def reset_db_test(db_engine):
    await reset_db(db_engine, Base)


@pytest.fixture(scope="function")
def faker():
    return Faker()


@pytest.fixture(scope="function")
def fake_users(faker):
    users = []
    for i in range(5):
        users.append(
            {
                "username": faker.user_name(),
                "password": faker.password(),
                "email": faker.email(),
            }
        )
    return users


@pytest_asyncio.fixture
async def client():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
