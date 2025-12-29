# tests/integration/test_delete_user.py

import pytest


@pytest.mark.asyncio
async def test_delete_user_good(client, fake_users):
    user = fake_users[1]

    r = await client.post("/register", json=user)
    assert r.status_code == 200

    r = await client.delete("/user/1")
    assert r.status_code == 200
    assert r.json()["detail"] == f"{user['username']} has been deleted"


@pytest.mark.asyncio
async def test_delete_user_not_found(client, fake_users):
    user = fake_users[1]

    r = await client.post("/register", json=user)
    assert r.status_code == 200

    r = await client.delete("/user/999999")
    assert r.status_code == 404
    assert r.json()["detail"] == "No such user"
