import pytest


@pytest.mark.asyncio
async def test_register_good(fake_users, client):
    user = fake_users[0]
    email_local, email_domain = user["email"].split("@", 1)

    payload = {
        "username": f'{user["username"]}_reg',
        "password": user["password"],
        "email": f"{email_local}+reg@{email_domain}",
    }

    response = await client.post("/register", json=payload)

    assert response.status_code == 200
    assert response.json() == {
        "username": f'{user["username"]}_reg',
        "status": "successfully registered",
    }


@pytest.mark.asyncio
async def test_register_good_one_more(fake_users, client):
    user = fake_users[1]
    email_local, email_domain = user["email"].split("@", 1)

    payload = {
        "username": f'{user["username"]}_reg2',
        "password": user["password"],
        "email": f"{email_local}+reg2@{email_domain}",
    }

    response = await client.post("/register", json=payload)

    assert response.status_code == 200
    assert response.json() == {
        "username": f'{user["username"]}_reg2',
        "status": "successfully registered",
    }


@pytest.mark.asyncio
async def test_register_bad_email_missing_at(fake_users, client):
    user = fake_users[2]
    invalid_email = user["email"].replace("@", "", 1)
    payload = {
        "username": user["username"],
        "password": user["password"],
        "email": invalid_email,
    }

    response = await client.post("/register", json=payload)

    assert response.status_code == 422
    assert response.json() == {
        "detail": "value is not a valid email address: An email address must have an @-sign."
    }


@pytest.mark.asyncio
async def test_register_bad_password_none(fake_users, client):
    user = fake_users[3]
    payload = {
        "username": user["username"],
        "password": None,
        "email": user["email"],
    }

    response = await client.post("/register", json=payload)

    assert response.status_code == 422
    assert response.json() == {"detail": "Input should be a valid string"}


@pytest.mark.asyncio
async def test_register_bad_email_missing_dot(fake_users, client):
    user = fake_users[4]

    payload = {
        "username": user["username"],
        "password": user["password"],
        "email": user["email"].replace(".", ""),
    }

    response = await client.post("/register", json=payload)

    assert response.status_code == 422
    assert response.json() == {
        "detail": "value is not a valid email address: The part after the @-sign is not valid. It should have a period."
    }


@pytest.mark.asyncio
async def test_register_bad_email_double_period(fake_users, client):
    user = fake_users[5]

    payload = {
        "username": user["username"],
        "password": user["password"],
        "email": user["email"].replace(".", "..", 1),
    }

    response = await client.post("/register", json=payload)

    assert response.status_code == 422
    assert response.json() == {
        "detail": "value is not a valid email address: An email address cannot have two periods in a row."
    }
