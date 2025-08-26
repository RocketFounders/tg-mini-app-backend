from fastapi import APIRouter, Depends
from starlette.requests import Request

from app.users.model import UserResponse, UserUpdateRequest
from app.users.service import UserService
from app.users.repository import UserRepository
from app.database.session import get_session
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/user", tags=["User"])


@router.get("/", response_model=UserResponse)
async def get_user(
    request: Request,
) -> UserResponse:
    user = request.state.user
    return UserResponse(**user.model_dump())


@router.put("/", response_model=UserResponse)
async def update_user(
    request: Request,
    update_data: UserUpdateRequest,
    session: AsyncSession = Depends(get_session)
) -> UserResponse:
    user = request.state.user
    
    user_repository = UserRepository(session)
    user_service = UserService(user_repository)
    
    updated_user = await user_service.update_user(user.telegram_id, update_data)
    
    return UserResponse(**updated_user.model_dump())