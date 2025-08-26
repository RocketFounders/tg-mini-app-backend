from typing import Annotated, Optional
from sqlalchemy import update
from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.database.session import get_session
from app.users.model import User, UserRequest
from app.utils.database import commit_with_handling


class UserRepository:
    def __init__(self, session: Annotated[AsyncSession, Depends(get_session)]):
        self._session = session

    async def create(self, user: UserRequest) -> User:
        user_db = User(**user.model_dump())

        self._session.add(user_db)
        await commit_with_handling(self._session)
        await self._session.refresh(user_db)

        return user_db

    async def get_by_telegram_id(self, telegram_id: str) -> User | None:
        statement = select(User).where(User.telegram_id == telegram_id)
        result = await self._session.execute(statement)
        user = result.scalar_one_or_none()
        
        if user:
            await self._session.refresh(user)
        
        return user

    async def get_by_id(self, user_id: int) -> User | None:
        return await self._session.get(User, user_id)
    
    async def update(self, user_id: int, data: dict) -> None:
        await self._session.execute(
            update(User).where(User.id == user_id).values(**data)
        )
        await self._session.commit()