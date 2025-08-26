from typing import AsyncGenerator, Generator

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

from app.database import engine


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSession(engine.engine) as session:
        try:
            yield session
        finally:
            await session.close()
