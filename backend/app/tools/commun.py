from app.services.movie_service import resolve_movie as _resolve_movie


async def resolve_movie(title: str) -> dict:
    """
    Look up a movie by title on TMDb and return its ID, poster, and year.

    Args:
        title: The movie title to look up.

    Returns:
        A dict with movie_id, title, poster, year.
    """
    return await _resolve_movie(title)

async def _resolve_tool_movie(
    movie_id: str,
    title: str,
    poster: str | None,
    year: int | None,
) -> dict:
    """
    If movie_id and title are already known, use them directly.
    Otherwise, resolve by title via TMDb.
    """
    if movie_id and title:
        return {
            "movie_id": movie_id,
            "title": title,
            "poster": poster,
            "year": year,
        }

    return await _resolve_movie(title)
          
