# app/api/watched.py

from fastapi import APIRouter, Depends, HTTPException
from prisma.models import User

from app.auth.clerk import get_current_user
from app.schemas.watched import AddWatchedRequest
from app.services.watched_service import (
    add_to_watched,
    remove_from_watched,
    get_watched,
)

router = APIRouter(
    prefix="/watched",
    tags=["Watched"],
)


@router.get("/")
async def list_user_watched(
    user: User = Depends(get_current_user),
):
    movies = await get_watched(user.id)

    return {
        "count": len(movies),
        "movies": movies,
    }


@router.post("/")
async def add_watched_movie(
    payload: AddWatchedRequest,
    user: User = Depends(get_current_user),
):
    try:
        movie = await add_to_watched(
            user_id=user.id,
            movie_id=payload.movie_id,
            title=payload.title,
            poster=payload.poster,
            year=payload.year,
            rating=payload.rating,
            review=payload.review,
        )

        return {
            "message": "Movie added to watched list.",
            "movie": movie,
        }

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )


@router.delete("/{movie_id}")
async def remove_watched_movie_by_id(
    movie_id: str,
    user: User = Depends(get_current_user),
):
    try:
        await remove_from_watched(
            user_id=user.id,
            movie_id=movie_id,
        )
        return {
            "message": "Movie removed from watched list.",
        }
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )