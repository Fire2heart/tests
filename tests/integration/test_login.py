# tests/integration/test_login.py

import pytest
import base64


def _basic_auth(username: str, password: str) -> dict:
    token = base64.b64encode(f"{username}:{password}".encode("utf-8")).decode("utf-8")
    return {"Authorization": f"Basic {token}"}


@pytest.mark.asyncio
async def test_login_success(client, fake_users):
    # 1) зарегистрируем пользователя
    user = fake_users[0]

    r = await client.post("/register", json=user)
    assert r.status_code == 200

    # 2) логинимся по basic auth
    headers = _basic_auth(user["username"], user["password"])
    response = await client.get("/login", headers=headers)

    assert response.status_code == 200
    data = response.json()
    assert data["username"] == user["username"]
    assert data["status"] == "authorized"


@pytest.mark.asyncio
async def test_login_wrong_password(client, fake_users):
    # 1) зарегистрируем пользователя
    user = fake_users[1]

    r = await client.post("/register", json=user)
    assert r.status_code == 200

    # 2) логин с неверным паролем
    headers = _basic_auth(user["username"], "wrongpass")
    response = await client.get("/login", headers=headers)

    assert response.status_code == 401
    data = response.json()
    assert data["detail"] == "Invalid credentials"


@pytest.mark.asyncio
async def test_login_unknown_user(client, fake_users):
    headers = _basic_auth("unknown_user", "whatever")
    response = await client.get("/login", headers=headers)

    assert response.status_code == 401
    data = response.json()
    assert data["detail"] == "Invalid credentials"
