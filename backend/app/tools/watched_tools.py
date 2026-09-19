from app.models import ListAction, WatchedResult
from .commun import _resolve_tool_movie

from app.services.watched_service import (
    add_to_watched,
    remove_from_watched,
    get_watched,
)


async def manage_watched(
    user_id: str,
    action: str,
    movie_id: str = "",
    title: str = "",
    poster: str | None = None,
    year: int | None = None,
) -> dict:
    
    """
    Add, remove, or list movies in the user's personal watched list.

    Args:
        user_id: The unique identifier for the user.
        action: The operation to perform - 'add', 'remove', or 'list'.
        movie_id: The ID of the movie (required for add/remove, ignored for list
        title: The movie title (required for add/remove, ignored for list).
        poster: The URL of the movie poster (optional, used for add).
        year: The release year of the movie (optional, used for add).
    
    Returns:
        A dict with status, current watched list, and count.
    """

    try:
        op = ListAction(action.strip().lower())
    except ValueError:
        return WatchedResult(
            status="error",
            message=f"Unknown action '{action}'.",
        ).model_dump()

    if op == ListAction.LIST:
        movies = await get_watched(user_id)

        return WatchedResult(
            status="listed",
            watched_list=[movie.title for movie in movies],
            count=len(movies),
            message=(
                f"{len(movies)} movie(s) in your watched list."
                if movies
                else "Your watched list is empty."
            ),
        ).model_dump()
    
    if op != ListAction.LIST and not title.strip():
        return WatchedResult(
            status="error",
            message="Movie title is required.",
        ).model_dump()

    movie = await _resolve_tool_movie(
        movie_id=movie_id,
        title=title,
        poster=poster,
        year=year,
    )

    if op == ListAction.ADD:
        try:

            await add_to_watched(
                user_id=user_id,
                movie_id=movie["movie_id"],
                title=movie["title"],
                poster=movie["poster"],
                year=movie["year"],
            )
        except ValueError as e:
            return WatchedResult(
                status="error",
                message=str(e),
            ).model_dump()

        movies = await get_watched(user_id)

        return WatchedResult(
            status="added",
            title=movie["title"],
            watched_list=[movie.title for movie in movies],
            count=len(movies),
            message=f"'{movie['title']}' added to your watched list.",
        ).model_dump()

    if op == ListAction.REMOVE:
        await remove_from_watched(
            user_id=user_id,
            movie_id=movie["movie_id"],
        )

        movies = await get_watched(user_id)

        return WatchedResult(
            status="removed",
            title=movie["title"],
            watched_list=[movie.title for movie in movies],
            count=len(movies),
            message=f"'{movie['title']}' removed from your watched list.",
        ).model_dump()