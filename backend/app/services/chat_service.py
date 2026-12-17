from prisma.models import ChatMessage

from app.db.chat_repo import (
    save_message,
    get_messages,
)


async def add_user_message(
    conversation_id: str,
    user_id: str,
    content: str,
) -> ChatMessage:
    return await save_message(
        conversation_id=conversation_id,
        user_id=user_id,
        role="user",
        content=content,
    )


async def add_assistant_message(
    conversation_id: str,
    user_id: str,
    content: str,
) -> ChatMessage:
    return await save_message(
        conversation_id=conversation_id,
        user_id=user_id,
        role="assistant",
        content=content,
    )


async def get_chat_history(
    conversation_id: str,
    limit: int = 50,
):
    return await get_messages(conversation_id, limit=limit)