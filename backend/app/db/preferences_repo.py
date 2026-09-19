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

    return await create_preferences(user_id)


async def update_preferences(
    user_id: str,
    favorite_genres: list[str] | None = None,
    favorite_actors: list[str] | None = None,
    favorite_directors: list[str] | None = None,
) -> UserPreferences:
    await get_or_create_preferences(user_id)

    data = {}

    if favorite_genres is not None:
        data["favoriteGenres"] = favorite_genres

    if favorite_actors is not None:
        data["favoriteActors"] = favorite_actors

    if favorite_directors is not None:
        data["favoriteDirectors"] = favorite_directors

    return await db.userpreferences.update(
        where={
            "userId": user_id,
        },
        data=data,
    )


async def add_favorite_genre(
    user_id: str,
    genre: str,
) -> UserPreferences:
    preferences = await get_or_create_preferences(user_id)

    genres = list(preferences.favoriteGenres)

    if genre not in genres:
        genres.append(genre)

    return await update_preferences(
        user_id=user_id,
        favorite_genres=genres,
    )


async def add_favorite_actor(
    user_id: str,
    actor: str,
) -> UserPreferences:
    preferences = await get_or_create_preferences(user_id)

    actors = list(preferences.favoriteActors)

    if actor not in actors:
        actors.append(actor)

    return await update_preferences(
        user_id=user_id,
        favorite_actors=actors,
    )


async def add_favorite_director(
    user_id: str,
    director: str,
) -> UserPreferences:
    preferences = await get_or_create_preferences(user_id)

    directors = list(preferences.favoriteDirectors)

    if director not in directors:
        directors.append(director)

    return await update_preferences(
        user_id=user_id,
        favorite_directors=directors,
    )

async def remove_favorite_genre(
    user_id: str,
    genre: str,
) -> UserPreferences:
    preferences = await get_or_create_preferences(user_id)

    genres = list(preferences.favoriteGenres)

    if genre in genres:
        genres.remove(genre)

    return await update_preferences(
        user_id=user_id,
        favorite_genres=genres,
    )

async def remove_favorite_actor(
    user_id: str,
    actor: str,
) -> UserPreferences:
    preferences = await get_or_create_preferences(user_id)

    actors = list(preferences.favoriteActors)

    if actor in actors:
        actors.remove(actor)

    return await update_preferences(
        user_id=user_id,
        favorite_actors=actors,
    )

async def remove_favorite_director(
    user_id: str,
    director: str,
) -> UserPreferences:
    preferences = await get_or_create_preferences(user_id)

    directors = list(preferences.favoriteDirectors)

    if director in directors:
        directors.remove(director)

    return await update_preferences(
        user_id=user_id,
        favorite_directors=directors,
    )


async def clear_preferences(
    user_id: str,
) -> None:
    preferences = await get_preferences(user_id)

    if not preferences:
        return

    await db.userpreferences.delete(
        where={
            "userId": user_id,
        }
    )