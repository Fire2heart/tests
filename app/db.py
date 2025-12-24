from app.models import UserInDB

fake_db: list[UserInDB] = []


def get_user_by_username(username: str) -> UserInDB | None:
    return next((user for user in fake_db if user.username == username), None)
