from fastapi import APIRouter, Depends, HTTPException
from prisma.models import User

from app.auth.clerk import get_current_user
from app.schemas.watchlist import AddWatchlistRequest
from app.services.watchlist_service import (
    add_to_watchlist,
    remove_from_watchlist,
    get_watchlist,
)

router = APIRouter(
    prefix="/watchlist",
    tags=["Watchlist"],
)


@router.get("/")
async def list_user_watchlist(
    user: User = Depends(get_current_user),
):
    movies = await get_watchlist(user.id)
    return {
        "count": len(movies),
        "movies": movies,
    }


@router.post("/")
async def add_watchlist_movie(
    payload: AddWatchlistRequest,
    user: User = Depends(get_current_user),
):
    try:
        movie = await add_to_watchlist(
            user_id=user.id,
            movie_id=payload.movie_id,
            title=payload.title,
            poster=payload.poster,
            year=payload.year,
        )
        return {
            "message": "Movie added to watchlist.",
            "movie": movie,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{movie_id}")
async def remove_watchlist_movie_by_id(
    movie_id: str,
    user: User = Depends(get_current_user),
):
    try:
        await remove_from_watchlist(
            user_id=user.id,
            movie_id=movie_id,
        )
        return {"message": "Movie removed from watchlist."}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))