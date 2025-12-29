import os
from dotenv import load_dotenv

from app.database.maintain_db import create_engine, create_session

from sqlalchemy.ext.asyncio import AsyncSession

load_dotenv()

user = os.getenv("DB_USER")
password = os.getenv("DB_PASSWORD")
host = os.getenv("DB_HOST")
port = os.getenv("DB_PORT")
name = os.getenv("DB_NAME")

DATABASE_URL = f"postgresql+asyncpg://{user}:{password}@{host}:{port}/{name}"

engine = create_engine(DATABASE_URL, False)
AsyncSessionLocal = create_session(engine)


async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session
