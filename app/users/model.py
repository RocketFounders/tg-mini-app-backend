from datetime import UTC, datetime
from enum import Enum
import sqlalchemy as sa
from pydantic import BaseModel
from sqlalchemy import Column, DateTime
from sqlalchemy.dialects import postgresql
from sqlmodel import Field, SQLModel


class UserGroupEnum(str, Enum):
    USER = "user"
    ADMIN = "admin"


class User(SQLModel, table=True):
    id: int = Field(default=None, primary_key=True)
    telegram_id: str = Field(unique=True, index=True)
    first_name: str
    last_name: str | None
    username: str | None
    language_code: str | None
    is_premium: bool | None = Field(default=False)
    photo_url: str | None = None
    timezone: str | None = Field(default=None, nullable=True)
    created_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), default=datetime.now(UTC))
    )
    group: UserGroupEnum = Field(
        sa_column=sa.Column(postgresql.ENUM(
            UserGroupEnum, name="user_group_enum"
        )),
        default=UserGroupEnum.USER,
    )
    
    # Социальные сети (можно изменять)
    instagram: str | None = None
    telegram_channel: str | None = None
    website: str | None = None
    other_social: str | None = None


class UserBase(BaseModel):
    telegram_id: str
    first_name: str
    last_name: str | None
    username: str | None
    language_code: str | None
    is_premium: bool | None
    photo_url: str | None = None
    group: UserGroupEnum | None
    timezone: str | None = None
    instagram: str | None = None
    telegram_channel: str | None = None
    website: str | None = None
    other_social: str | None = None


class UserRequest(UserBase):
    pass


class UserResponse(UserBase):
    id: int
    created_at: datetime


class UserUpdateRequest(BaseModel):
    instagram: str | None = None
    telegram_channel: str | None = None
    website: str | None = None
    other_social: str | None = None


SQLModel.model_rebuild()