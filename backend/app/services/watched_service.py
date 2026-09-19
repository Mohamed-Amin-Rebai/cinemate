from prisma.models import WatchedMovie

from app.db.watched_repo import (
    add_movie,
    remove_movie,
    list_movies,
    exists,
)


async def add_to_watched(
    user_id: str,
    movie_id: str,
    title: str,
    poster: str | None = None,
    year: int | None = None,
    rating: float | None = None,
    review: str | None = None,
) -> WatchedMovie:
    movie_exists = await exists(
        user_id=user_id,
        movie_id=movie_id,
    )

    if movie_exists:
        raise ValueError(
            f"Movie '{title}' is already in the user's watched list."
        )

    return await add_movie(
        user_id=user_id,
        movie_id=movie_id,
        title=title,
        poster=poster,
        year=year,
        rating=rating,
        review=review,
    )


async def remove_from_watched(
    user_id: str,
    movie_id: str,
) -> None:
    movie_exists = await exists(
        user_id=user_id,
        movie_id=movie_id,
    )

    if not movie_exists:
        raise ValueError(
            "Movie is not in the user's watched list."
        )

    await remove_movie(
        user_id=user_id,
        movie_id=movie_id,
    )


async def get_watched(
    user_id: str,
) -> list[WatchedMovie]:
    return await list_movies(
        user_id=user_id,
    )


async def is_in_watched(
    user_id: str,
    movie_id: str,
) -> bool:
    return await exists(
        user_id=user_id,
        movie_id=movie_id,
    )