from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.middlewares import TelegramAuthMiddleware
from app.users.router import router as user_router

app = FastAPI(title="Telegram Mini App Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(TelegramAuthMiddleware)

app.include_router(user_router, prefix="/api")

@app.get("/")
async def root():
    return {"message": "Telegram Mini App Backend"}

@app.get("/api/ping")
async def ping():
    return {"message": "pong", "status": "ok"}
