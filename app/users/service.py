import json
from typing import Annotated

from fastapi import HTTPException
from fastapi.params import Depends

from app.users.model import User, UserGroupEnum, UserRequest, UserResponse, UserUpdateRequest
from app.users.repository import UserRepository
from app.utils.errors import InvalidInitDataError
from app.utils.telegram import parse_init_data


class UserService:
    def __init__(self, repository: Annotated[UserRepository, Depends(UserRepository)]):
        self._repository = repository

    async def get_user(
        self,
        telegram_id: str,
    ) -> UserResponse | None:
        user = await self._repository.get_by_telegram_id(telegram_id)
        return UserResponse(**user.model_dump())

    async def login_or_create_user(self, init_data: str) -> User:
        try:
            parsed_data = parse_init_data(init_data)
            user_data = json.loads(parsed_data.get("user", "{}"))
            telegram_id = str(user_data.get("id"))
        except ValueError:
            raise InvalidInitDataError from None

        if not telegram_id:
            raise HTTPException(status_code=400, detail="Telegram ID is missing")

        existing_user = await self._repository.get_by_telegram_id(telegram_id)
        if existing_user:
            return existing_user

        user_request = UserRequest(
            telegram_id=telegram_id,
            group=UserGroupEnum.USER,
            **user_data
        )

        new_user = await self._repository.create(user_request)
        return new_user
    
    async def update_user(self, telegram_id: str, update_data: UserUpdateRequest) -> User:
        user = await self._repository.get_by_telegram_id(telegram_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Обновляем только социальные сети
        update_dict = {k: v for k, v in update_data.model_dump().items() if v is not None}
        
        if update_dict:
            await self._repository.update(user.id, update_dict)
            # Получаем обновленного пользователя
            user = await self._repository.get_by_telegram_id(telegram_id)
        
        return user