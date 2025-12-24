import pytest
import bcrypt
from fastapi.testclient import TestClient

from app.main import app
from app.db import fake_db
from app.models import UserInDB


def get_hashed_password(password: str):
    hashed_password = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode(
        "utf-8"
    )
    return hashed_password


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
def clear_db():
    fake_db.clear()
    fake_db.append(
        UserInDB(
            username="Sanya",
            hashed_password=get_hashed_password("huypizda52"),
            email="sanya@example.com",
        )
    )
    fake_db.append(
        UserInDB(
            username="user1",
            hashed_password=get_hashed_password("password123"),
            email="sanya@example.com",
        )
    )
    yield
    fake_db.clear()
