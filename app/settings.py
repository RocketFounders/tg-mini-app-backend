import os
from enum import Enum
from pydantic_settings import BaseSettings


class StageEnum(str, Enum):
    LOCAL = "local"
    DEV = "dev"
    PROD = "prod"


class Settings(BaseSettings):
    postgres_dsn: str = "postgresql+asyncpg://user:password@localhost:5432/tg_mini_app"
    bot_token: str = ""
    stage: StageEnum = StageEnum.LOCAL

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()