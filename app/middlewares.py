from typing import Awaitable, Callable

from fastapi import HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response, JSONResponse
from app.utils.telegram import auth


class TelegramAuthMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request: Request,
                       call_next: Callable[[Request],
                       Awaitable[Response]]) -> Response:

        if request.method == "OPTIONS":
            return await call_next(request)
        
        try:
            user = await auth(request)
            request.state.user = user  
            return await call_next(request)
        except HTTPException as e:
            return JSONResponse(
                content={"detail": e.detail},
                status_code=e.status_code
            )
