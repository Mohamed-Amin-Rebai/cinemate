from app.models import ListAction, WatchlistResult
from .commun import _resolve_tool_movie

from app.services.watchlist_service import (
    add_to_watchlist,
    remove_from_watchlist,
    get_watchlist,
)



async def manage_watchlist(
    user_id: str,
    action: str,
    movie_id: str = "",
    title: str = "",
    poster: str | None = None,
    year: int | None = None,
) -> dict:
    
    """
    Add, remove, or list movies in the user's personal watchlist.
    
    Args:
        user_id: The unique identifier for the user.
        action: The operation to perform - 'add', 'remove', or 'list'.
        movie_id: The ID of the movie (required for add/remove, ignored for list).
        title: The movie title (required for add/remove, ignored for list).
        poster: The URL of the movie poster (optional, used for add).
        year: The release year of the movie (optional, used for add).
    
    Returns:
        A dict with status, current watchlist, and count.
    """

    try:
        op = ListAction(action.strip().lower())
    except ValueError:
        return WatchlistResult(
            status="error",
            message=f"Unknown action '{action}'.",
        ).model_dump()

    if op == ListAction.LIST:
        movies = await get_watchlist(user_id)

        return WatchlistResult(
            status="listed",
            watchlist=[movie.title for movie in movies],
            count=len(movies),
            message=(
                f"{len(movies)} movie(s) on your watchlist."
                if movies
                else "Your watchlist is empty."
            ),
        ).model_dump()
    
    if op != ListAction.LIST and not title.strip():
        return WatchlistResult(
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
            await add_to_watchlist(
                user_id=user_id,
                movie_id=movie["movie_id"],
                title=movie["title"],
                poster=movie["poster"],
                year=movie["year"],
            )
        except ValueError as e:
            return WatchlistResult(
                status="error",
                message=str(e),
            ).model_dump()

        movies = await get_watchlist(user_id)

        return WatchlistResult(
            status="added",
            title=movie["title"],
            watchlist=[movie.title for movie in movies],
            count=len(movies),
            message=f"'{movie['title']}' added to your watchlist.",
        ).model_dump()

    if op == ListAction.REMOVE:
        await remove_from_watchlist(
            user_id=user_id,
            movie_id=movie["movie_id"],
        )

        movies = await get_watchlist(user_id)

        return WatchlistResult(
            status="removed",
            title=movie["title"],
            watchlist=[movie.title for movie in movies],
            count=len(movies),
            message=f"'{movie['title']}' removed from your watchlist.",
        ).model_dump()