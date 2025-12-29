import pytest


@pytest.mark.asyncio
async def test_login_good(fake_users, client):
    user = fake_users[0]

    response = await client.get("/login", auth=(user["username"], user["password"]))

    assert response.status_code == 200
    assert response.json() == {"username": user["username"], "status": "authorized"}


@pytest.mark.asyncio
async def test_login_good_one_more(fake_users, client):
    user = fake_users[1]

    response = await client.get("/login", auth=(user["username"], user["password"]))

    assert response.status_code == 200
    assert response.json() == {"username": user["username"], "status": "authorized"}


@pytest.mark.asyncio
async def test_login_bad_password(fake_users, client):
    user = fake_users[2]

    response = await client.get("/login", auth=(user["username"], "wrongpassword"))

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid credentials"}


@pytest.mark.asyncio
async def test_login_bad_username(fake_users, client):
    user = fake_users[3]

    response = await client.get("/login", auth=("nonexistent_user", user["password"]))

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid credentials"}


@pytest.mark.asyncio
async def test_login_bad_password_none(fake_users, client):
    user = fake_users[4]

    response = await client.get("/login", auth=(user["username"], ""))

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid credentials"}


@pytest.mark.asyncio
async def test_login_bad_username_none(fake_users, client):
    user = fake_users[5]

    response = await client.get("/login", auth=("", user["password"]))

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid credentials"}


@pytest.mark.asyncio
async def test_login_bad_all_none(fake_users, client):
    response = await client.get("/login")

    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}
