import pytest
from app.security import get_current_user
from app.main import app
from app.database.models_db import User


def override_get_current_user():
    return User(
        id=1,
        username="test",
        email="test@example.com",
        hashed_password="hashed",
    )


@pytest.mark.asyncio
async def test_get_users(fake_users, client):
    app.dependency_overrides[get_current_user] = override_get_current_user

    try:
        response = await client.get("/users")

        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) == len(fake_users)

    finally:
        app.dependency_overrides = {}


@pytest.mark.asyncio
async def test_get_users_empty(fake_session, client):
    app.dependency_overrides[get_current_user] = override_get_current_user
    fake_session._users.clear()

    try:
        response = await client.get("/users")

        assert response.status_code == 200
        assert response.json() == []

    finally:
        app.dependency_overrides = {}
