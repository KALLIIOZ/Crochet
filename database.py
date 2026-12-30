from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import text
from sqlmodel import SQLModel
from typing import Annotated
from fastapi import Depends

sqlite_url = "sqlite+aiosqlite:///worker.db" 
engine = create_async_engine(sqlite_url)

AsyncSessionLocal = async_sessionmaker(
    bind=engine, 
    class_=AsyncSession, 
    expire_on_commit=False
)

async def get_session():
    async with AsyncSessionLocal() as session:
        yield session

SessionDep = Annotated[AsyncSession, Depends(get_session)]

async def create_db_and_tables():
    async with engine.begin() as conn:
        await conn.execute(text("PRAGMA journal_mode=WAL;"))
        
        await conn.execute(text("PRAGMA synchronous=NORMAL;"))
        
        await conn.run_sync(SQLModel.metadata.create_all)