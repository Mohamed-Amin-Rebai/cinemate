import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings

from app.api.watchlist import router as watchlist_router
from app.api.watched import router as watched_router
from app.api.preferences import router as preferences_router
from app.api.chat import router as chat_router
from app.api.conversations import router as conversations_router
from app.api.webhooks import router as webhooks_router

from app.agents.toolsets import close_mcp_toolsets
from app.db.prisma import db
from app.middleware.rate_limit import api_rate_limit
from app.services.movie_service import close_http_client

logger = logging.getLogger(__name__)


def _get_cors_origins() -> list[str]:
    return get_settings().cors_origins


@asynccontextmanager
async def lifespan(app: FastAPI):
    # ---- startup ----
    await db.connect()
    try:
        yield
    finally:
        # ---- shutdown ----
        await close_mcp_toolsets()
        await close_http_client()
        await db.disconnect()


app = FastAPI(
    title="CineMate API",
    description="AI-powered movie intelligence platform",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health", tags=["Health"])
async def health():
    """Liveness probe."""
    return {"status": "ok"}


@app.get("/ready", tags=["Health"])
async def ready():
    """Readiness probe checking database connectivity."""
    try:
        if not db.is_connected():
            await db.connect()
        await db.user.find_first()
        return {"status": "ready"}
    except Exception as exc:
        logger.warning("Readiness check failed: %s", exc)
        return JSONResponse(
            status_code=503,
            content={"status": "unavailable", "detail": "Database connection failed"},
        )


app.include_router(watchlist_router, dependencies=[Depends(api_rate_limit)])
app.include_router(watched_router, dependencies=[Depends(api_rate_limit)])
app.include_router(preferences_router, dependencies=[Depends(api_rate_limit)])
app.include_router(chat_router)
app.include_router(conversations_router, dependencies=[Depends(api_rate_limit)])
app.include_router(webhooks_router)


app.add_middleware(
    CORSMiddleware,
    allow_origins=_get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)