import pytest


@pytest.mark.asyncio
async def test_delete_user_good(fake_users, client):
    user = fake_users[0]

    response = await client.delete(f"/user/{user['id']}")

    assert response.status_code == 200
    assert response.json() == {"detail": f"{user['username']} has been deleted"}

    follow_up = await client.get(f"/user/{user['id']}")
    assert follow_up.status_code == 404
    assert follow_up.json() == {"detail": "No such user"}


@pytest.mark.asyncio
async def test_delete_user_bad(client):
    response = await client.delete("/user/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "No such user"}


@pytest.mark.asyncio
async def test_delete_user_existing_then_repeat(fake_users, client):
    user = fake_users[1]

    response = await client.delete(f"/user/{user['id']}")

    assert response.status_code == 200
    assert response.json() == {"detail": f"{user['username']} has been deleted"}

    response = await client.delete(f"/user/{user['id']}")
    assert response.status_code == 404
    assert response.json() == {"detail": "No such user"}
