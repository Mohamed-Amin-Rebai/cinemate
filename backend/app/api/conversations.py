from fastapi import APIRouter, Depends, HTTPException
from prisma.models import User

from app.auth.clerk import get_current_user
from app.schemas.conversation import (
    RenameConversationRequest,
)
from app.services.conversation_service import (
    create_new_conversation,
    get_conversation_by_id,
    get_user_conversations,
    update_conversation_title,
)
from app.services.chat_service import get_chat_history

router = APIRouter(
    prefix="/conversations",
    tags=["Conversations"],
)


def _assert_owner(conversation, user: User) -> None:
    """
    Raise 404 if the conversation doesn't exist or doesn't belong to the user.
    We use 404 (not 403) to avoid leaking whether a conversation exists.
    """
    if not conversation or conversation.userId != user.id:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found",
        )


@router.post("/")
async def create_conversation(
    user: User = Depends(get_current_user),
):
    conversation = await create_new_conversation(
        user_id=user.id,
    )

    return {
        "conversation_id": conversation.id,
    }


@router.get("/user")
async def list_conversations(
    user: User = Depends(get_current_user),
):
    conversations = await get_user_conversations(user.id)

    return {
        "count": len(conversations),
        "conversations": [
            {
                "conversation_id": c.id,
                "title": c.title,
                "updated_at": c.updatedAt,
            }
            for c in conversations
        ],
    }


@router.patch("/{conversation_id}")
async def rename_conversation(
    conversation_id: str,
    payload: RenameConversationRequest,
    user: User = Depends(get_current_user),
):
    existing = await get_conversation_by_id(conversation_id)
    _assert_owner(existing, user)

    conversation = await update_conversation_title(
        conversation_id,
        payload.title,
    )

    return {
        "conversation_id": conversation.id,
        "title": conversation.title,
        "updated_at": conversation.updatedAt,
    }


@router.get("/{conversation_id}/messages")
async def get_conversation_messages(
    conversation_id: str,
    user: User = Depends(get_current_user),
):
    conversation = await get_conversation_by_id(conversation_id)
    _assert_owner(conversation, user)

    messages = await get_chat_history(conversation_id)

    return [
        {
            "role": m.role,
            "content": m.content,
        }
        for m in messages
    ]


@router.delete("/{conversation_id}")
async def delete_conversation_route(
    conversation_id: str,
    user: User = Depends(get_current_user),
):
    existing = await get_conversation_by_id(conversation_id)
    _assert_owner(existing, user)

    from app.services.conversation_service import remove_conversation
    await remove_conversation(conversation_id)

    return {
        "message": "Conversation deleted successfully.",
        "conversation_id": conversation_id,
    }