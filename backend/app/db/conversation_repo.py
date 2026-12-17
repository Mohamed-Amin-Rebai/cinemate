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
    limit: int = 50,
) -> list[Conversation]:
    return await db.conversation.find_many(
        where={
            "userId": user_id,
        },
        order={
            "updatedAt": "desc",
        },
        take=limit,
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


async def delete_conversation(
    conversation_id: str,
) -> bool:
    await db.chatmessage.delete_many(
        where={
            "conversationId": conversation_id,
        }
    )
    result = await db.conversation.delete(
        where={
            "id": conversation_id,
        }
    )
    return result is not None