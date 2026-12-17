import json
import logging

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.genai import types
from prisma.models import User

from app.schemas.chat import ChatRequest, ChatResponse
from app.adk.runner import runner
from app.adk.session import session_service
from app.adk.rehydrate import rehydrate_session
from app.auth.clerk import get_current_user
from app.middleware.rate_limit import chat_rate_limit
from app.services.chat_service import (
    add_user_message,
    add_assistant_message,
)
from app.services.conversation_service import (
    get_conversation_by_id,
    update_conversation_title,
    generate_conversation_title,
)

logger = logging.getLogger(__name__)

APP_NAME = "cinemate"

router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)


async def _prepare_chat_turn(
    payload: ChatRequest,
    user: User,
) -> tuple[str, types.Content]:
    """Validate ownership, ensure ADK session exists, update title, and persist user message."""
    conversation_id = payload.conversation_id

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
        session = await rehydrate_session(
            conversation_id=conversation_id,
            user_id=user.id,
        )
    elif "user_id" not in session.state:
        session.state["user_id"] = user.id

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
    return conversation_id, user_message


@router.post(
    "/stream",
    dependencies=[Depends(chat_rate_limit)],
)
async def chat_stream(
    payload: ChatRequest,
    user: User = Depends(get_current_user),
):
    conversation_id, user_message = await _prepare_chat_turn(payload, user)

    async def event_generator():
        collected_chunks: list[str] = []
        final_response_parts: list[str] = []
        run_config = RunConfig(streaming_mode=StreamingMode.SSE)
        try:
            async for event in runner.run_async(
                user_id=user.id,
                session_id=conversation_id,
                new_message=user_message,
                run_config=run_config,
            ):
                if not event.content or not event.content.parts:
                    continue

                if getattr(event, "partial", False):
                    for part in event.content.parts:
                        text = getattr(part, "text", None)
                        if text:
                            collected_chunks.append(text)
                            data = json.dumps({"type": "chunk", "content": text})
                            yield f"data: {data}\n\n"
                elif event.is_final_response():
                    for part in event.content.parts:
                        text = getattr(part, "text", None)
                        if text:
                            final_response_parts.append(text)
                            if not collected_chunks:
                                data = json.dumps({"type": "chunk", "content": text})
                                yield f"data: {data}\n\n"

            final_text = (
                "\n".join(final_response_parts)
                if final_response_parts
                else "".join(collected_chunks)
            )
            if not final_text:
                final_text = "I couldn't generate a response. Please try again."
                data = json.dumps({"type": "chunk", "content": final_text})
                yield f"data: {data}\n\n"

            await add_assistant_message(
                conversation_id=conversation_id,
                user_id=user.id,
                content=final_text,
            )

            done_data = json.dumps({"type": "done", "response": final_text})
            yield f"data: {done_data}\n\n"

        except Exception as e:
            logger.exception("Chat generation failed in stream: %s", e)
            err_data = json.dumps({
                "type": "error",
                "detail": "AI service temporarily unavailable. Please try again shortly.",
            })
            yield f"data: {err_data}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.post(
    "/",
    response_model=ChatResponse,
    dependencies=[Depends(chat_rate_limit)],
)
async def chat(
    payload: ChatRequest,
    user: User = Depends(get_current_user),
):
    conversation_id, user_message = await _prepare_chat_turn(payload, user)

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