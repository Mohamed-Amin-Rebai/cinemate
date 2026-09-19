from prisma.models import User

from app.db.user_repo import get_or_create_user


async def ensure_user(
    clerk_id: str,
    email: str | None = None,
    username: str | None = None,
) -> User:
    return await get_or_create_user(
        clerk_id=clerk_id,
        email=email,
        username=username,
    )