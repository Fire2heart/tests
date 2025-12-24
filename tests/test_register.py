import pytest


@pytest.mark.parametrize(
    "payload, expected_status, expected_response",
    [
        (
            {
                "username": "Sanya_reg",
                "password": "huypizda52",
                "email": "sanyareg@example.com",
            },
            200,
            {"username": "Sanya_reg", "status": "successfully registered"},
        ),
        (
            {
                "username": "user1_reg",
                "password": "password123",
                "email": "user1@example.com",
            },
            200,
            {"username": "user1_reg", "status": "successfully registered"},
        ),
        (
            {
                "username": "a",
                "password": "short",
                "email": "invalidemail.com",
            },
            422,
            {
                "detail": "value is not a valid email address: An email address must have an @-sign."
            },  # Ожидаемый ответ для неверного email
        ),  # Невалидный email
        (
            {
                "username": "Sanya",
                "password": None,
                "email": "sanya@example.com",
            },
            422,
            {
                "detail": "Input should be a valid string"
            },  # Ожидаемый ответ для отсутствующего пароля
        ),  # Нет пароля
        (
            {
                "username": "newuser",
                "password": "password123",
                "email": "newuser@domain",
            },
            422,
            {
                "detail": "value is not a valid email address: The part after the @-sign is not valid. It should have a period."
            },  # Некорректный email (отсутствует точка перед доменом)
        ),  # Некорректный email (отсутствует точка перед доменом)
        (
            {
                "username": "user2",
                "password": "password123",
                "email": "user2@domain..com",
            },
            422,
            {
                "detail": "value is not a valid email address: An email address cannot have two periods in a row."
            },  # Некорректный email (два дефиса подряд)
        ),  # Некорректный email (два дефиса подряд)
    ],
)
def test_register(payload, expected_status, expected_response, client):
    response = client.post("/register", json=payload)

    assert response.status_code == expected_status
    assert response.json() == expected_response
