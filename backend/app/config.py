"""Centralized application settings loaded once from environment / .env."""

import os
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()


def _parse_int(raw: str, default: int) -> int:
    try:
        return int(raw.strip())
    except ValueError:
        return default


class Settings(BaseModel):
    gemini_model: str = ""

    tmdb_api_key: str = ""
    tmdb_base_url: str = "https://api.themoviedb.org/3"
    movie_cache_ttl_days: int = 7

    clerk_issuer: str = ""
    clerk_jwt_key: str = ""
    clerk_authorized_parties: set[str] = set()
    clerk_webhook_secret: str = ""

    cors_origins: list[str] = ["http://localhost:3000"]

    rate_limit_chat_per_minute: int = 20
    rate_limit_api_per_minute: int = 120


def get_settings() -> Settings:
    """Build Settings from current environment variables (test-friendly)."""
    raw_azp = os.environ.get("CLERK_AUTHORIZED_PARTIES", "")
    azp_set = {origin.strip() for origin in raw_azp.split(",") if origin.strip()}

    raw_cors = os.environ.get("CORS_ORIGINS", "http://localhost:3000")
    cors_list = [o.strip().rstrip("/") for o in raw_cors.split(",") if o.strip()]

    return Settings(
        gemini_model=os.environ.get("GEMINI_MODEL", "").strip(),
        tmdb_api_key=os.environ.get("TMDB_API_KEY", "").strip(),
        tmdb_base_url=os.environ.get("TMDB_BASE_URL", "https://api.themoviedb.org/3").strip(),
        movie_cache_ttl_days=_parse_int(os.environ.get("MOVIE_CACHE_TTL_DAYS", "7"), 7),
        clerk_issuer=os.environ.get("CLERK_ISSUER", "").strip().rstrip("/"),
        clerk_jwt_key=os.environ.get("CLERK_JWT_KEY", "").strip().replace("\\n", "\n"),
        clerk_authorized_parties=azp_set,
        clerk_webhook_secret=os.environ.get("CLERK_WEBHOOK_SECRET", "").strip(),
        cors_origins=cors_list or ["http://localhost:3000"],
        rate_limit_chat_per_minute=_parse_int(
            os.environ.get("RATE_LIMIT_CHAT_PER_MINUTE", "20"), 20
        ),
        rate_limit_api_per_minute=_parse_int(
            os.environ.get("RATE_LIMIT_API_PER_MINUTE", "120"), 120
        ),
    )
