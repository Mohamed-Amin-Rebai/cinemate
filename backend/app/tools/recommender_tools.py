# ---------------------------------------------------------------------------
# Recommendation tools (read-only, for RecommenderAgent)
# ---------------------------------------------------------------------------

from app.services.recommendation_service import (
    get_user_preferences as _get_user_preferences,
    get_user_watched_movies as _get_user_watched_movies,
    get_user_watchlist_movies as _get_user_watchlist_movies,
    get_recommendation_candidates as _get_recommendation_candidates,
)


async def fetch_user_taste_profile(user_id: str) -> dict:
    """
    Fetch the user's preferences, watched list, and watchlist in one call.

    Args:
        user_id: The unique identifier for the user.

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
    user_id: str,
    movie_id: str,
) -> list[dict]:
    """
    Fetch movies similar to `movie_id` from TMDb, already filtered to exclude
    anything the user has watched or put on their watchlist.

    Args:
        user_id: The unique identifier for the user.
        movie_id: The TMDb ID of the movie to find similar titles for.

    Returns:
        A list of candidate dicts with movie_id, title, poster, year, reason.
    """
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