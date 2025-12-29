from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import text


class Base(DeclarativeBase):
    pass


def create_engine(db_url: str, echo: bool):
    return create_async_engine(db_url, echo=echo)


def create_session(engine):
    return async_sessionmaker(engine, expire_on_commit=False)


async def reset_db(engine, base=Base) -> None:
    async with engine.begin() as conn:
        await conn.run_sync(base.metadata.drop_all)
        await conn.run_sync(base.metadata.create_all)


async def check_connection(engine):
    async with engine.connect() as conn:
        result = await conn.execute(text("SELECT 1"))
        print(result.scalar())
