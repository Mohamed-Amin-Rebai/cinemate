from prisma.models import Watchlist
from prisma.errors import UniqueViolationError
from app.db.prisma import db


async def add_movie(
    user_id: str,
    movie_id: str,
    title: str,
    poster: str | None = None,
    year: int | None = None,
) -> Watchlist:
    try:
        return await db.watchlist.create(
            data={
                "userId": user_id,
                "movieId": movie_id,
                "title": title,
                "poster": poster,
                "year": year,
            }
        )
    except UniqueViolationError:
        raise ValueError(f"Movie '{title}' is already in your watchlist.")


async def remove_movie(
    user_id: str,
    movie_id: str,
) -> bool:
    count = await db.watchlist.delete_many(
        where={
            "userId": user_id,
            "movieId": movie_id,
        }
    )
    return count > 0


async def list_movies(
    user_id: str,
) -> list[Watchlist]:
    return await db.watchlist.find_many(
        where={
            "userId": user_id,
        },
        order={
            "addedAt": "desc",
        },
    )


async def exists(
    user_id: str,
    movie_id: str,
) -> bool:
    movie = await db.watchlist.find_first(
        where={
            "userId": user_id,
            "movieId": movie_id,
        }
    )
    return movie is not None