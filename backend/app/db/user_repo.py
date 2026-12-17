from prisma.models import User
from prisma.errors import UniqueViolationError

from app.db.prisma import db


async def get_user_by_clerk_id(
    clerk_id: str,
) -> User | None:
    return await db.user.find_unique(
        where={
            "clerkId": clerk_id,
        }
    )
    
async def get_user_by_id(
    user_id: str,
) -> User | None:
    return await db.user.find_unique(
        where={
            "id": user_id,
        }
    )


async def create_user(
    clerk_id: str,
    email: str | None = None,
    username: str | None = None,
) -> User:
    return await db.user.create(
        data={
            "clerkId": clerk_id,
            "email": email,
            "username": username,
        }
    )


async def get_or_create_user(
    clerk_id: str,
    email: str | None = None,
    username: str | None = None,
) -> User:
    user = await get_user_by_clerk_id(
        clerk_id=clerk_id,
    )

    if user:
        updates = {}

        if email and user.email != email:
            updates["email"] = email

        if username and user.username != username:
            updates["username"] = username

        if updates:
            user = await db.user.update(
                where={"id": user.id},
                data=updates,
            )

        return user

    try:
        return await create_user(
            clerk_id=clerk_id,
            email=email,
            username=username,
        )
    except UniqueViolationError:
        return await get_user_by_clerk_id(
            clerk_id=clerk_id,
        )


async def delete_user_by_clerk_id(clerk_id: str) -> bool:
    """
    Delete a user and all of their associated records (messages, conversations,
    watchlist, watched movies, preferences) by Clerk ID.
    """
    user = await get_user_by_clerk_id(clerk_id=clerk_id)
    if not user:
        return False

    await db.chatmessage.delete_many(where={"userId": user.id})
    await db.conversation.delete_many(where={"userId": user.id})
    await db.watchlist.delete_many(where={"userId": user.id})
    await db.watchedmovie.delete_many(where={"userId": user.id})
    await db.userpreferences.delete_many(where={"userId": user.id})
    await db.user.delete(where={"id": user.id})
    return True