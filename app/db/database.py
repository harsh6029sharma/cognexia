from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession,async_sessionmaker,AsyncAttrs
from sqlalchemy.orm import DeclarativeBase
from decouple import config
from typing import AsyncGenerator,Annotated
from fastapi import Depends

DB_USER=config("DB_USER")
DB_PASS=config("DB_PASS")
DB_NAME=config("DB_NAME")
DB_PORT=config("DB_PORT")

DATABASE_URL_ASYNC=f"postgresql+asyncpg://{DB_USER}:{DB_PASS}@localhost:{DB_PORT}/{DB_NAME}"

engine = create_async_engine(DATABASE_URL_ASYNC, echo=True, future=True)

async_session = async_sessionmaker(bind=engine, expire_on_commit=False)


# this is the base class for creating models
class Base(DeclarativeBase, AsyncAttrs):
    pass


async def create_tables():
    from app.models.auth_models import User, RefreshToken
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Tables C1reated...")

async def get_session() -> AsyncGenerator[AsyncSession,None]:
    async with async_session() as session:
        yield session


sessionDep = Annotated[AsyncSession, Depends(get_session)]