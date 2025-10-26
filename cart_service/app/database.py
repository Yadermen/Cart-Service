from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.config import get_db_config

sync_engine = create_engine(get_db_config().DATABASE_URL, echo=True)
sync_sessionmaker = sessionmaker(
    sync_engine, autoflush=False, expire_on_commit=False, class_=Session
)
engine = create_async_engine(
    get_db_config().ASYNC_DATABASE_URL, future=True, echo=True
)
async_sessionmaker_ = async_sessionmaker(
    engine, autoflush=False, expire_on_commit=False, class_=AsyncSession
)


async def get_async_session():
    async with async_sessionmaker_() as session:
        try:
            yield session
        finally:
            await session.close()


class Base(DeclarativeBase):
    pass
