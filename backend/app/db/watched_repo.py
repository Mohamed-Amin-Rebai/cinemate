from prisma.models import WatchedMovie
from prisma.errors import UniqueViolationError
from app.db.prisma import db


async def add_movie(
    user_id: str,
    movie_id: str,
    title: str,
    poster: str | None = None,
    year: int | None = None,
    rating: float | None = None,
    review: str | None = None,
) -> WatchedMovie:
    try:
        return await db.watchedmovie.create(
            data={
                "userId": user_id,
                "movieId": movie_id,
                "title": title,
                "poster": poster,
                "year": year,
                "rating": rating,
                "review": review,
            }
        )
    except UniqueViolationError:
        raise ValueError(f"Movie '{title}' is already in your watched list.")


async def remove_movie(
    user_id: str,
    movie_id: str,
) -> bool:
    count = await db.watchedmovie.delete_many(
        where={
            "userId": user_id,
            "movieId": movie_id,
        }
    )
    return count > 0


async def list_movies(
    user_id: str,
) -> list[WatchedMovie]:
    return await db.watchedmovie.find_many(
        where={
            "userId": user_id,
        },
        order={
            "createdAt": "desc",
        },
    )


async def exists(
    user_id: str,
    movie_id: str,
) -> bool:
    movie = await db.watchedmovie.find_first(
        where={
            "userId": user_id,
            "movieId": movie_id,
        }
    )
    return movie is not None