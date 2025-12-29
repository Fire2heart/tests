# tests/integration/test_get_user.py

import pytest
import base64


def _basic_auth(username: str, password: str) -> dict:
    token = base64.b64encode(f"{username}:{password}".encode("utf-8")).decode("utf-8")
    return {"Authorization": f"Basic {token}"}


@pytest.mark.asyncio
async def test_get_user_success(client, fake_users):
    # 1) зарегистрируем пользователя
    user = fake_users[0]

    r = await client.post("/register", json=user)
    assert r.status_code == 200

    # 2) получим id через /users (он требует BasicAuth)
    headers = _basic_auth(user["username"], user["password"])
    r_users = await client.get("/users", headers=headers)
    assert r_users.status_code == 200
    users = r_users.json()
    user = next(u for u in users if u["username"] == user["username"])
    user_id = user["id"]

    # 3) запросим /user/{id}
    r_get = await client.get(f"/user/{user_id}")
    assert r_get.status_code == 200
    data = r_get.json()

    assert data["id"] == user_id
    assert data["username"] == user["username"]
    assert data["email"] == user["email"]
    assert "hashed_password" not in data


@pytest.mark.asyncio
async def test_get_user_not_found(client):
    r = await client.get("/user/999999")
    assert r.status_code == 404
    assert r.json()["detail"] == "No such user"
