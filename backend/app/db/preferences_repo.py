from prisma.models import UserPreferences
from app.db.prisma import db


async def get_preferences(
    user_id: str,
) -> UserPreferences | None:
    return await db.userpreferences.find_unique(
        where={
            "userId": user_id,
        }
    )


async def create_preferences(
    user_id: str,
) -> UserPreferences:
    return await db.userpreferences.create(
        data={
            "userId": user_id,
            "favoriteGenres": [],
            "favoriteActors": [],
            "favoriteDirectors": [],
        }
    )


async def get_or_create_preferences(
    user_id: str,
) -> UserPreferences:
    preferences = await get_preferences(user_id)
    if preferences:
        return preferences

    try:
        return await create_preferences(user_id)
    except Exception:
        # Concurrent create safety
        existing = await get_preferences(user_id)
        if existing:
            return existing
        raise


async def update_preferences(
    user_id: str,
    favorite_genres: list[str] | None = None,
    favorite_actors: list[str] | None = None,
    favorite_directors: list[str] | None = None,
) -> UserPreferences:
    create_data = {
        "userId": user_id,
        "favoriteGenres": favorite_genres or [],
        "favoriteActors": favorite_actors or [],
        "favoriteDirectors": favorite_directors or [],
    }

    update_data = {}
    if favorite_genres is not None:
        update_data["favoriteGenres"] = favorite_genres
    if favorite_actors is not None:
        update_data["favoriteActors"] = favorite_actors
    if favorite_directors is not None:
        update_data["favoriteDirectors"] = favorite_directors

    return await db.userpreferences.upsert(
        where={
            "userId": user_id,
        },
        data={
            "create": create_data,
            "update": update_data,
        },
    )


async def add_favorite_genre(
    user_id: str,
    genre: str,
) -> UserPreferences:
    preferences = await get_or_create_preferences(user_id)
    genres = list(preferences.favoriteGenres)
    if genre not in genres:
        genres.append(genre)
        return await db.userpreferences.update(
            where={"userId": user_id},
            data={"favoriteGenres": genres},
        )
    return preferences


async def add_favorite_actor(
    user_id: str,
    actor: str,
) -> UserPreferences:
    preferences = await get_or_create_preferences(user_id)
    actors = list(preferences.favoriteActors)
    if actor not in actors:
        actors.append(actor)
        return await db.userpreferences.update(
            where={"userId": user_id},
            data={"favoriteActors": actors},
        )
    return preferences


async def add_favorite_director(
    user_id: str,
    director: str,
) -> UserPreferences:
    preferences = await get_or_create_preferences(user_id)
    directors = list(preferences.favoriteDirectors)
    if director not in directors:
        directors.append(director)
        return await db.userpreferences.update(
            where={"userId": user_id},
            data={"favoriteDirectors": directors},
        )
    return preferences


async def remove_favorite_genre(
    user_id: str,
    genre: str,
) -> UserPreferences:
    preferences = await get_or_create_preferences(user_id)
    genres = list(preferences.favoriteGenres)
    if genre in genres:
        genres.remove(genre)
        return await db.userpreferences.update(
            where={"userId": user_id},
            data={"favoriteGenres": genres},
        )
    return preferences


async def remove_favorite_actor(
    user_id: str,
    actor: str,
) -> UserPreferences:
    preferences = await get_or_create_preferences(user_id)
    actors = list(preferences.favoriteActors)
    if actor in actors:
        actors.remove(actor)
        return await db.userpreferences.update(
            where={"userId": user_id},
            data={"favoriteActors": actors},
        )
    return preferences


async def remove_favorite_director(
    user_id: str,
    director: str,
) -> UserPreferences:
    preferences = await get_or_create_preferences(user_id)
    directors = list(preferences.favoriteDirectors)
    if director in directors:
        directors.remove(director)
        return await db.userpreferences.update(
            where={"userId": user_id},
            data={"favoriteDirectors": directors},
        )
    return preferences


async def clear_preferences(
    user_id: str,
) -> None:
    await db.userpreferences.delete_many(
        where={
            "userId": user_id,
        }
    )