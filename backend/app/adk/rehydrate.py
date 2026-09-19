"""
Replay stored Mongo chat messages into an ADK session so the agent
retains context after server restarts (InMemorySessionService is ephemeral).
"""

import logging

from google.adk.events import Event
from google.genai import types

from app.adk.session import session_service
from app.services.chat_service import get_chat_history

logger = logging.getLogger(__name__)

APP_NAME = "cinemate"


async def rehydrate_session(
    conversation_id: str,
    user_id: str,
) -> None:
    """
    Create an ADK session for `conversation_id` and replay all prior
    Mongo messages into it so the agent sees the full history.
    """
    session = await session_service.create_session(
        app_name=APP_NAME,
        user_id=user_id,
        session_id=conversation_id,
        state={"user_id": user_id},
    )

    history = await get_chat_history(conversation_id)

    if not history:
        return

    for msg in history:
        if not msg.content:
            continue

        try:
            event = Event(
                author=msg.role,  # "user" or "assistant"
                content=types.Content(
                    role=msg.role,
                    parts=[types.Part(text=msg.content)],
                ),
            )
            await session_service.append_event(session, event)
        except Exception:
            logger.exception(
                "Failed to replay message into session %s",
                conversation_id,
            )