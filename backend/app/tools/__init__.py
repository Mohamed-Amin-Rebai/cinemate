# backend/app/tools/__init__.py
from .commun import resolve_movie
from .watchlist_tools import manage_watchlist
from .watched_tools import manage_watched
from .recommender_tools import (
    fetch_user_taste_profile,
    fetch_similar_movie_candidates,
)

__all__ = [
    "resolve_movie",
    "manage_watchlist",
    "manage_watched",
    "fetch_user_taste_profile",
    "fetch_similar_movie_candidates",
]