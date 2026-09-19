from prisma.models import Conversation

from app.db.prisma import db


async def create_conversation(
    user_id: str,
    title: str,
) -> Conversation:
    return await db.conversation.create(
        data={
            "userId": user_id,
            "title": title,
        }
    )


async def get_conversation(
    conversation_id: str,
) -> Conversation | None:
    return await db.conversation.find_unique(
        where={
            "id": conversation_id,
        }
    )


async def list_conversations(
    user_id: str,
) -> list[Conversation]:
    return await db.conversation.find_many(
        where={
            "userId": user_id,
        },
        order={
            "updatedAt": "desc",
        },
        take=10,
    )


async def rename_conversation(
    conversation_id: str,
    title: str,
) -> Conversation:
    return await db.conversation.update(
        where={
            "id": conversation_id,
        },
        data={
            "title": title,
        },
    )