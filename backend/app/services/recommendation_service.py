from prisma.models import UserPreferences

from app.db.preferences_repo import get_preferences
from app.db.watchlist_repo import list_movies as list_watchlist_movies
from app.db.watched_repo import list_movies as list_watched_movies
from app.models import MovieRecommendation

from app.services.movie_service import (
    discover_movies,
    get_similar_movies,
)



async def get_user_preferences(
    user_id: str,
) -> UserPreferences | None:
    return await get_preferences(user_id)

async def get_user_watched_movies(
    user_id: str,
):
    return await list_watched_movies(user_id)

async def get_user_watchlist_movies(
    user_id: str,
):
    return await list_watchlist_movies(user_id)

async def _filter_unseen_candidates(
    user_id: str,
    candidates: list[dict],
    reason: str,
) -> list[MovieRecommendation]:
    watched = await get_user_watched_movies(user_id)
    watchlist = await get_user_watchlist_movies(user_id)

    watched_ids = {movie.movieId for movie in watched}
    watchlist_ids = {movie.movieId for movie in watchlist}

    filtered = []
    for movie in candidates:
        if movie["movie_id"] in watched_ids or movie["movie_id"] in watchlist_ids:
            continue

        filtered.append(
            MovieRecommendation(
                movie_id=movie["movie_id"],
                title=movie["title"],
                poster=movie["poster"],
                year=movie["year"],
                reason=reason,
            )
        )

    return filtered[:10]


async def get_recommendation_candidates(
    user_id: str,
    movie_id: str,
) -> list[MovieRecommendation]:
    candidates = await get_similar_movies(movie_id)
    return await _filter_unseen_candidates(
        user_id=user_id,
        candidates=candidates,
        reason="Similar to movies you enjoyed.",
    )


async def get_discover_candidates(
    user_id: str,
    genre: str | None = None,
) -> list[MovieRecommendation]:
    candidates = await discover_movies(genre=genre)
    reason = f"Popular {genre} pick." if genre else "Trending movie this week."
    return await _filter_unseen_candidates(
        user_id=user_id,
        candidates=candidates,
        reason=reason,
    )


async def build_recommendation_prompt_context(
    user_id: str,
    movie_id: str,
) -> dict:
    preferences = await get_preferences(user_id)

    candidates = await get_recommendation_candidates(
        user_id=user_id,
        movie_id=movie_id,
    )

    if not preferences:
        return {
            "favorite_genres": [],
            "favorite_actors": [],
            "favorite_directors": [],
            "recommendations": candidates,
        }

    return {
        "favorite_genres": preferences.favoriteGenres,
        "favorite_actors": preferences.favoriteActors,
        "favorite_directors": preferences.favoriteDirectors,
        "recommendations": candidates,
    }
