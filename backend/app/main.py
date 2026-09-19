from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.watchlist import router as watchlist_router
from app.api.watched import router as watched_router
from app.api.preferences import router as preferences_router
from app.api.chat import router as chat_router
from app.api.conversations import router as conversations_router
from app.api.webhooks import router as webhooks_router


from app.db.prisma import db

@asynccontextmanager
async def lifespan(app: FastAPI):
    # ---- startup ----
    await db.connect()
    try:
        yield
    finally:
        # ---- shutdown ----
        await db.disconnect()

app = FastAPI(
    title="CineMate API",
    description="AI-powered movie intelligence platform",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(watchlist_router)
app.include_router(watched_router)
app.include_router(preferences_router)
app.include_router(chat_router)
app.include_router(conversations_router)
app.include_router(webhooks_router)



app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://cinemate.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)