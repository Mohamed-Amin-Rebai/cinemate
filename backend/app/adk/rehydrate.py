"""
Replay stored Mongo chat messages into an ADK session so the agent
retains context after server restarts (InMemorySessionService is ephemeral).
"""

import logging

from google.adk.events import Event
from google.adk.sessions import Session
from google.genai import types

from app.adk.session import session_service
from app.services.chat_service import get_chat_history

logger = logging.getLogger(__name__)

APP_NAME = "cinemate"
REHYDRATE_MESSAGE_LIMIT = 40


async def rehydrate_session(
    conversation_id: str,
    user_id: str,
    limit: int = REHYDRATE_MESSAGE_LIMIT,
) -> Session:
    """
    Create an ADK session for `conversation_id` and replay up to the last
    `limit` Mongo messages into it so the agent retains recent context.
    """
    session = await session_service.create_session(
        app_name=APP_NAME,
        user_id=user_id,
        session_id=conversation_id,
        state={"user_id": user_id},
    )

    history = await get_chat_history(conversation_id, limit=limit)

    if not history:
        return session

    if len(history) > limit:
        history = history[-limit:]

    for msg in history:
        if not msg.content:
            continue

        try:
            gemini_role = "model" if msg.role == "assistant" else "user"
            event = Event(
                author=gemini_role,
                content=types.Content(
                    role=gemini_role,
                    parts=[types.Part(text=msg.content)],
                ),
            )
            await session_service.append_event(session, event)
        except Exception:
            logger.exception(
                "Failed to replay message into session %s",
                conversation_id,
            )

    return session