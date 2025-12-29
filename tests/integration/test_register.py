# tests/integration/test_register.py

import pytest


@pytest.mark.asyncio
async def test_register_success(client, fake_users):
    user = fake_users[0]

    response = await client.post("/register", json=user)

    assert response.status_code == 200
    data = response.json()
    assert data["username"] == user["username"]
    assert data["status"] == "successfully registered"
    assert "hashed_password" not in data


@pytest.mark.asyncio
async def test_register_duplicate_username(client, fake_users):
    user = fake_users[1]

    # Первый раз — успех
    r1 = await client.post("/register", json=user)
    assert r1.status_code == 200

    # Второй раз — ошибка
    r2 = await client.post("/register", json=user)

    assert r2.status_code == 409

    data = r2.json()
    assert data["detail"] == "User already exists"


@pytest.mark.asyncio
async def test_register_invalid_email(client, fake_users):
    user = fake_users[2]
    user["email"] = "bad_email"

    response = await client.post("/register", json=user)
    assert response.status_code in (400, 422)
