from typing import AsyncGenerator
from sqlmodel.ext.asyncio.session import AsyncSession 
from sqlalchemy.ext.asyncio import create_async_engine 
from sqlalchemy.orm import sessionmaker
from app.config import settings
from app.database.models import SQLModel 

DATABASE_URL = settings.DATABASE_URL

engine = create_async_engine(DATABASE_URL, echo=False)

async_session_maker = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

async def create_db_and_tables():
    """Initializes the database and creates all tables if they don't exist."""
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI Dependency: Yields a new database session for a request."""
    async with async_session_maker() as session:
        yield session