# test_get_user.py

import pytest
import pytest_asyncio

from app.models import UserToShow


@pytest.mark.asyncio
async def test_get_user_good(fake_users, client):
    user = fake_users[0]

    response = await client.get(f"/user/{user['id']}")

    assert response.status_code == 200
    assert (
        response.json()
        == UserToShow(
            id=user["id"],
            username=user["username"],
            email=user["email"],
        ).model_dump()
    )


@pytest.mark.asyncio
async def test_get_user_bad(client):
    response = await client.get("/user/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "No such user"}
