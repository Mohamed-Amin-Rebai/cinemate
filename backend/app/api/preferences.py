# app/api/preferences.py

from fastapi import APIRouter, Depends
from prisma.models import User

from app.auth.clerk import get_current_user
from app.schemas.preferences import (
    UpdatePreferencesRequest,
    AddGenreRequest,
    AddActorRequest,
    AddDirectorRequest,
)
from app.db.preferences_repo import (
    get_preferences,
    update_preferences,
    add_favorite_genre,
    add_favorite_actor,
    add_favorite_director,
    remove_favorite_genre,
    remove_favorite_actor,
    remove_favorite_director,
)

router = APIRouter(
    prefix="/preferences",
    tags=["Preferences"],
)


@router.get("/")
async def get_user_preferences(
    user: User = Depends(get_current_user),
):
    preferences = await get_preferences(user.id)

    if not preferences:
        return {
            "favoriteGenres": [],
            "favoriteActors": [],
            "favoriteDirectors": [],
        }

    return preferences


@router.put("/")
async def update_user_preferences(
    payload: UpdatePreferencesRequest,
    user: User = Depends(get_current_user),
):
    preferences = await update_preferences(
        user_id=user.id,
        favorite_genres=payload.favorite_genres,
        favorite_actors=payload.favorite_actors,
        favorite_directors=payload.favorite_directors,
    )

    return {
        "message": "Preferences updated successfully.",
        "preferences": preferences,
    }


@router.post("/genre")
async def add_genre(
    payload: AddGenreRequest,
    user: User = Depends(get_current_user),
):
    preferences = await add_favorite_genre(
        user_id=user.id,
        genre=payload.genre,
    )

    return {
        "message": f"Genre '{payload.genre}' added.",
        "preferences": preferences,
    }


@router.post("/actor")
async def add_actor(
    payload: AddActorRequest,
    user: User = Depends(get_current_user),
):
    preferences = await add_favorite_actor(
        user_id=user.id,
        actor=payload.actor,
    )

    return {
        "message": f"Actor '{payload.actor}' added.",
        "preferences": preferences,
    }


@router.post("/director")
async def add_director(
    payload: AddDirectorRequest,
    user: User = Depends(get_current_user),
):
    preferences = await add_favorite_director(
        user_id=user.id,
        director=payload.director,
    )

    return {
        "message": f"Director '{payload.director}' added.",
        "preferences": preferences,
    }
    
@router.delete("/genre/{genre}")
async def remove_genre_path_route(
    genre: str,
    user: User = Depends(get_current_user),
):
    preferences = await remove_favorite_genre(
        user_id=user.id,
        genre=genre,
    )
    return {
        "message": f"Genre '{genre}' removed.",
        "preferences": preferences,
    }


@router.delete("/genre")
async def remove_genre_route(
    payload: AddGenreRequest,
    user: User = Depends(get_current_user),
):
    preferences = await remove_favorite_genre(
        user_id=user.id,
        genre=payload.genre,
    )
    return {
        "message": f"Genre '{payload.genre}' removed.",
        "preferences": preferences,
    }


@router.delete("/actor/{actor}")
async def remove_actor_path_route(
    actor: str,
    user: User = Depends(get_current_user),
):
    preferences = await remove_favorite_actor(
        user_id=user.id,
        actor=actor,
    )
    return {
        "message": f"Actor '{actor}' removed.",
        "preferences": preferences,
    }


@router.delete("/actor")
async def remove_actor_route(
    payload: AddActorRequest,
    user: User = Depends(get_current_user),
):
    preferences = await remove_favorite_actor(
        user_id=user.id,
        actor=payload.actor,
    )
    return {
        "message": f"Actor '{payload.actor}' removed.",
        "preferences": preferences,
    }


@router.delete("/director/{director}")
async def remove_director_path_route(
    director: str,
    user: User = Depends(get_current_user),
):
    preferences = await remove_favorite_director(
        user_id=user.id,
        director=director,
    )
    return {
        "message": f"Director '{director}' removed.",
        "preferences": preferences,
    }


@router.delete("/director")
async def remove_director_route(
    payload: AddDirectorRequest,
    user: User = Depends(get_current_user),
):
    preferences = await remove_favorite_director(
        user_id=user.id,
        director=payload.director,
    )
    return {
        "message": f"Director '{payload.director}' removed.",
        "preferences": preferences,
    }