# conftest.py

from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pytest
import pytest_asyncio
import httpx
import bcrypt
from faker import Faker
from sqlalchemy.sql.selectable import Select
from sqlalchemy.sql.dml import Delete

from app.main import app
from app.database.real_db import get_db
from app.database.models_db import User


def get_hashed_password(password: str):
    hashed_password = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode(
        "utf-8"
    )
    return hashed_password


class FakeScalarResult:
    def __init__(self, items):
        self._items = list(items)

    def all(self):
        return list(self._items)


class FakeResult:
    def __init__(self, items):
        self._items = list(items)

    def scalar_one_or_none(self):
        return self._items[0] if self._items else None

    def scalars(self):
        return FakeScalarResult(self._items)


class FakeAsyncSession:
    def __init__(self, users):
        self._users = users

    async def execute(self, stmt):
        if isinstance(stmt, Select):
            params = stmt.compile().params
            if not params:
                return FakeResult(self._users)
            if "id_1" in params:
                items = [u for u in self._users if u.id == params["id_1"]]
                return FakeResult(items)
            if "username_1" in params and "email_1" in params:
                items = [
                    u
                    for u in self._users
                    if u.username == params["username_1"]
                    or u.email == params["email_1"]
                ]
                return FakeResult(items)
            if "username_1" in params:
                items = [u for u in self._users if u.username == params["username_1"]]
                return FakeResult(items)
            return FakeResult([])

        if isinstance(stmt, Delete):
            params = stmt.compile().params
            user_id = params.get("id_1")
            user = next((u for u in self._users if u.id == user_id), None)
            if user:
                self._users.remove(user)
                return FakeResult([user])
            return FakeResult([])

        return FakeResult([])

    def add(self, user):
        if getattr(user, "id", None) is None:
            next_id = max((u.id for u in self._users), default=0) + 1
            user.id = next_id
        self._users.append(user)

    async def commit(self):
        return None


@pytest_asyncio.fixture
async def client():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.fixture(scope="session")
def faker():
    return Faker()


@pytest.fixture(scope="session")
def fake_users(faker):
    users = []
    for i in range(6):
        users.append(
            {
                "id": i + 1,
                "username": faker.user_name(),
                "password": faker.password(),
                "email": faker.email(),
            }
        )
    return users


@pytest.fixture
def db_users(fake_users):
    return [
        User(
            id=user["id"],
            username=user["username"],
            hashed_password=get_hashed_password(user["password"]),
            email=user["email"],
        )
        for user in fake_users
    ]


@pytest.fixture
def fake_session(db_users):
    return FakeAsyncSession(db_users)


@pytest.fixture(autouse=True)
def override_get_db(fake_session):
    async def _get_db():
        yield fake_session

    app.dependency_overrides[get_db] = _get_db
    yield
    app.dependency_overrides = {}
