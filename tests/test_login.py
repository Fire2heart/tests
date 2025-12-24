import pytest


@pytest.mark.parametrize(
    "username, password, expected_status, expected_response",
    [
        # Успешный логин
        ("Sanya", "huypizda52", 200, {"username": "Sanya", "status": "authorized"}),
        # Успешный логин другого пользователя
        ("user1", "password123", 200, {"username": "user1", "status": "authorized"}),
        # Неверный логин - неправильный пароль
        ("Sanya", "wrongpassword", 401, {"detail": "Invalid credentials"}),
        # Неверный логин - неправильное имя пользователя
        ("nonexistent_user", "password123", 401, {"detail": "Invalid credentials"}),
        # Отсутствие учетных данных (например, отсутствие заголовка Authorization)
        (None, None, 401, {"detail": "Not authenticated"}),
    ],
)
def test_login(username, password, expected_status, expected_response, client):
    response = (
        client.get("/login", auth=(username, password))
        if username is not None and password is not None
        else client.get("/login")
    )

    assert response.status_code == expected_status
    assert response.json() == expected_response
