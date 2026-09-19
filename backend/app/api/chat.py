from fastapi import APIRouter, Depends, HTTPException
from google.genai import types
from prisma.models import User

from app.schemas.chat import ChatRequest, ChatResponse
from app.adk.runner import runner
from app.adk.session import session_service
from app.adk.rehydrate import rehydrate_session
from app.auth.clerk import get_current_user
from app.services.chat_service import (
    add_user_message,
    add_assistant_message,
)
from app.services.conversation_service import (
    get_conversation_by_id,
    update_conversation_title,
    generate_conversation_title,
)

import logging

logger = logging.getLogger(__name__)

APP_NAME = "cinemate"

router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)


@router.post(
    "/",
    response_model=ChatResponse,
)
async def chat(
    payload: ChatRequest,
    user: User = Depends(get_current_user),
):
    conversation_id = payload.conversation_id

    # Ownership check — prevents chatting into someone else's conversation.
    conversation = await get_conversation_by_id(conversation_id)
    if not conversation or conversation.userId != user.id:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found",
        )

    session = await session_service.get_session(
        app_name=APP_NAME,
        user_id=user.id,
        session_id=conversation_id,
    )

    if not session:
        await rehydrate_session(
            conversation_id=conversation_id,
            user_id=user.id,
        )

    if conversation.title == "New Chat":
        title = generate_conversation_title(payload.message)
        await update_conversation_title(conversation_id, title)

    await add_user_message(
        conversation_id=conversation_id,
        user_id=user.id,
        content=payload.message,
    )

    user_message = types.Content(
        role="user",
        parts=[types.Part(text=payload.message)],
    )

    final_response = None

    try:
        async for event in runner.run_async(
            user_id=user.id,
            session_id=conversation_id,
            new_message=user_message,
        ):
            if (
                event.is_final_response()
                and event.content
                and event.content.parts
            ):
                text_parts = [
                    part.text
                    for part in event.content.parts
                    if getattr(part, "text", None)
                ]
                if text_parts:
                    final_response = "\n".join(text_parts)

    except Exception:
        logger.exception("Chat generation failed")
        raise HTTPException(
            status_code=503,
            detail="AI service temporarily unavailable. Please try again shortly.",
        )

    if not final_response:
        return ChatResponse(
            response="I couldn't generate a response. Please try again."
        )

    await add_assistant_message(
        conversation_id=conversation_id,
        user_id=user.id,
        content=final_response,
    )

    return ChatResponse(response=final_response)