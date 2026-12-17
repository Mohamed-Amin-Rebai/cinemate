from datetime import datetime, timezone

from prisma.models import MovieCache

from app.db.prisma import db


async def get_movie(
    movie_id: str,
) -> MovieCache | None:
    return await db.moviecache.find_unique(
        where={
            "movieId": movie_id,
        }
    )


async def save_movie(
    movie_id: str,
    title: str,
    year: int | None = None,
    plot: str | None = None,
    genre: str | None = None,
    director: str | None = None,
    actors: str | None = None,
    imdb_rating: float | None = None,
    rotten_rating: int | None = None,
    poster: str | None = None,
    raw_response: dict | None = None,
) -> MovieCache:
    create_data = {
        "movieId": movie_id,
        "title": title,
        "year": year,
        "plot": plot,
        "genre": genre,
        "director": director,
        "actors": actors,
        "imdbRating": imdb_rating,
        "rottenRating": rotten_rating,
        "poster": poster,
        "rawResponse": raw_response,
    }
    update_data = {k: v for k, v in create_data.items() if v is not None and k != "movieId"}
    update_data["cachedAt"] = datetime.now(timezone.utc)

    return await db.moviecache.upsert(
        where={
            "movieId": movie_id,
        },
        data={
            "create": create_data,
            "update": update_data,
        },
    )



async def update_movie(
    movie_id: str,
    **updates,
) -> MovieCache:
    return await db.moviecache.update(
        where={
            "movieId": movie_id,
        },
        data=updates,
    )
    
async def get_movie_by_title(
    title: str,
) -> MovieCache | None:
    return await db.moviecache.find_first(
        where={
            "title": {
                "equals": title,
                "mode": "insensitive",
            }
        }
    )