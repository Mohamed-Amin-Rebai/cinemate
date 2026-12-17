from prisma.models import ChatMessage

from app.db.prisma import db


async def save_message(
    conversation_id: str,
    user_id: str,
    role: str,
    content: str,
) -> ChatMessage:
    return await db.chatmessage.create(
        data={
            "conversationId": conversation_id,
            "userId": user_id,
            "role": role,
            "content": content,
        }
    )


async def get_messages(
    conversation_id: str,
    limit: int = 50,
) -> list[ChatMessage]:
    messages = await db.chatmessage.find_many(
        where={
            "conversationId": conversation_id,
        },
        order={
            "createdAt": "desc",
        },
        take=limit,
    )
    return list(reversed(messages))