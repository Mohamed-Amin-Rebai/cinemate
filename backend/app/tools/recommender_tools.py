# ---------------------------------------------------------------------------
# Recommendation tools (read-only, for RecommenderAgent)
# ---------------------------------------------------------------------------

from google.adk.tools.tool_context import ToolContext

from app.services.recommendation_service import (
    get_user_preferences as _get_user_preferences,
    get_user_watched_movies as _get_user_watched_movies,
    get_user_watchlist_movies as _get_user_watchlist_movies,
    get_recommendation_candidates as _get_recommendation_candidates,
    get_discover_candidates as _get_discover_candidates,
)


async def fetch_user_taste_profile(tool_context: ToolContext) -> dict:
    """
    Fetch the user's preferences, watched list, and watchlist in one call.

    Returns:
        A dict with:
          - favorite_genres: list[str]
          - favorite_actors: list[str]
          - favorite_directors: list[str]
          - watched_titles: list[str]
          - watchlist_titles: list[str]
          - watched_movie_ids: list[str]
          - watchlist_movie_ids: list[str]
    """
    user_id = tool_context.state.get("user_id")
    if not user_id:
        return {"status": "error", "message": "Invalid user context."}

    preferences = await _get_user_preferences(user_id)
    watched = await _get_user_watched_movies(user_id)
    watchlist = await _get_user_watchlist_movies(user_id)

    return {
        "favorite_genres": list(preferences.favoriteGenres) if preferences else [],
        "favorite_actors": list(preferences.favoriteActors) if preferences else [],
        "favorite_directors": list(preferences.favoriteDirectors) if preferences else [],
        "watched_titles": [m.title for m in watched],
        "watchlist_titles": [m.title for m in watchlist],
        "watched_movie_ids": [m.movieId for m in watched],
        "watchlist_movie_ids": [m.movieId for m in watchlist],
    }


async def fetch_similar_movie_candidates(
    movie_id: str,
    tool_context: ToolContext,
) -> list[dict]:
    """
    Fetch movies similar to `movie_id` from TMDb, already filtered to exclude
    anything the user has watched or put on their watchlist.

    Args:
        movie_id: The TMDb ID of the movie to find similar titles for.

    Returns:
        A list of candidate dicts with movie_id, title, poster, year, reason.
    """
    user_id = tool_context.state.get("user_id")
    if not user_id:
        return []

    candidates = await _get_recommendation_candidates(
        user_id=user_id,
        movie_id=movie_id,
    )

    return [
        {
            "movie_id": c.movie_id,
            "title": c.title,
            "poster": c.poster,
            "year": c.year,
            "reason": c.reason,
        }
        for c in candidates
    ]


async def fetch_discover_movie_candidates(
    tool_context: ToolContext,
    genre: str = "",
) -> list[dict]:
    """
    Fetch trending or genre-specific movie candidates from TMDb, already
    filtered to exclude anything the user has watched or put on their watchlist.

    Args:
        genre: Optional genre name (e.g. 'sci-fi', 'thriller', 'drama').
               Leave empty for trending movies.

    Returns:
        A list of candidate dicts with movie_id, title, poster, year, reason.
    """
    user_id = tool_context.state.get("user_id")
    if not user_id:
        return []

    candidates = await _get_discover_candidates(
        user_id=user_id,
        genre=genre.strip() or None,
    )

    return [
        {
            "movie_id": c.movie_id,
            "title": c.title,
            "poster": c.poster,
            "year": c.year,
            "reason": c.reason,
        }
        for c in candidates
    ]