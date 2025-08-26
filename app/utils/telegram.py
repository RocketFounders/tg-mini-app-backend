import logging
import urllib.parse
from typing import Any, Dict
import hmac
import hashlib
import base64
import json
from fastapi import HTTPException
from app.settings import settings, StageEnum
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.engine import engine
from app.users.model import User


WEB_APP_KEY = b"WebAppData"
SECRET_KEY = settings.bot_token.encode()

def parse_init_data(init_data: str) -> Dict[str, Any]:
    try:
        return dict(urllib.parse.parse_qsl(init_data))
    except Exception as e:
        logging.error(f"Error parsing init_data: {e}")
        raise ValueError(f"Error parsing init_data: {e}") from e


def validate_init_data(init_data: str) -> bool:
    try:
        parsed_data = parse_init_data(init_data)
        received_hash = parsed_data.pop("hash", None)
        if not isinstance(received_hash, str):
            logging.warning("Missing or invalid hash in init_data")
            return False

        data_check_string = "\n".join(
            f"{k}={v}" for k, v in sorted(parsed_data.items())
        ).encode()

        secret_key = hmac.new(
            WEB_APP_KEY, settings.bot_token.encode(), hashlib.sha256
        ).digest()

        calculated_hash = hmac.new(
            secret_key, data_check_string, hashlib.sha256
        ).hexdigest()

        is_valid = calculated_hash == received_hash
        if not is_valid:
            logging.warning("Hash does not match")
        return is_valid
    except Exception as e:
        logging.error(f"Error validating init_data: {e}")
        return False


async def verify_app_token(init_data):
    from app.users.repository import UserRepository
    from app.users.service import UserService

    if not validate_init_data(init_data):
        raise HTTPException(status_code=401, detail="Invalid Telegram initData")

    try:
        async with AsyncSession(engine) as session:
            user_repository = UserRepository(session)
            user_service = UserService(user_repository)

            await user_service.login_or_create_user(init_data)

    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Authentication failed: {str(e)}")


def verify_bot_token(token):
    if not token or "." not in token:
        raise HTTPException(status_code=401, detail="Invalid bot token")

    try:
        payload_b64, signature_b64 = token.split(".", 1)

        expected_signature = hmac.new(
            SECRET_KEY, payload_b64.encode(), hashlib.sha256
        ).digest()
        expected_signature_b64 = base64.urlsafe_b64encode(expected_signature).decode()

        if not hmac.compare_digest(expected_signature_b64, signature_b64):
            raise HTTPException(status_code=401, detail="Invalid bot signature")

        payload_json = base64.urlsafe_b64decode(payload_b64.encode()).decode()
        payload = json.loads(payload_json)

        return payload

    except Exception:
        raise HTTPException(status_code=401, detail="Invalid bot token")


async def auth(request) -> User:
    from app.users.repository import UserRepository
    from app.users.service import UserService
    if settings.stage != StageEnum.LOCAL:
        app_token = request.headers.get("x-telegram-init-data")
        bot_token = request.headers.get("x-bot-auth")

        if not app_token and not bot_token:
            raise HTTPException(status_code=401, detail="Missing initData or bot token")

        if bot_token:
            payload = verify_bot_token(bot_token)
            telegram_id = payload.get("telegram_id")
            if not telegram_id:
                raise HTTPException(status_code=401, detail="User ID missing in token")

            async with AsyncSession(engine) as session:
                repo = UserRepository(session)
                print(telegram_id)
                user = await repo.get_by_telegram_id(telegram_id)
                print(user)
                if not user:
                    raise HTTPException(status_code=404, detail="User not found")
                return user

        else:
            if not validate_init_data(app_token):
                raise HTTPException(status_code=401, detail="Invalid Telegram initData")

            async with AsyncSession(engine) as session:
                repo = UserRepository(session)
                service = UserService(repo)
                user = await service.login_or_create_user(app_token)
                return user

    else:
        # from app.users.model import User
        # return User(id=1, first_name="Test", telegram_id="123456789") # for local stage use your User
        raise HTTPException(status_code=401, detail="Missing initData or bot token")
