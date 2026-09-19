from prisma.models import Watchlist

from app.db.prisma import db


async def add_movie(
    user_id: str,
    movie_id: str,
    title: str,
    poster: str | None = None,
    year: int | None = None,
) -> Watchlist:
    if await exists(user_id, movie_id):
        raise ValueError(f"Movie with ID {movie_id} already exists in the watchlist.")
    
    return await db.watchlist.create(
        data={
            "userId": user_id,
            "movieId": movie_id,
            "title": title,
            "poster": poster,
            "year": year,
        }
    )


async def remove_movie(
    user_id: str,
    movie_id: str,
) -> None:
    movie = await db.watchlist.find_first(
        where={
            "userId": user_id,
            "movieId": movie_id,
        }
    )

    if movie:
        await db.watchlist.delete(
            where={
                "id": movie.id,
            }
        )


async def list_movies(
    user_id: str,
) -> list[Watchlist]:
    return await db.watchlist.find_many(
        where={
            "userId": user_id,
        }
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