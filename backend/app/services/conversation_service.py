from app.db.conversation_repo import (
    create_conversation,
    get_conversation,
    list_conversations,
    rename_conversation,
    delete_conversation,
)


def generate_conversation_title(
    first_message: str,
) -> str:
    words = first_message.strip().split()
    
    if not words:
        return "New Chat"

    title = " ".join(words[:3])

    if len(words) > 3:
        title += "..."

    return title[:50]


async def create_new_conversation(
    user_id: str,
):
    return await create_conversation(
        user_id=user_id,
        title="New Chat",
    )

async def get_conversation_by_id(
    conversation_id: str,
):
    return await get_conversation(conversation_id)

async def get_user_conversations(
    user_id: str,
):
    return await list_conversations(user_id)


async def update_conversation_title(
    conversation_id: str,
    title: str,
):
    return await rename_conversation(
        conversation_id,
        title,
    )


async def remove_conversation(
    conversation_id: str,
):
    return await delete_conversation(conversation_id)