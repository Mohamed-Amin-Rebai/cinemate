"""
Agent-level callbacks.

`before_agent_callback` and `after_agent_callback` fire around the agent's
entire turn. Useful for request logging and response tracing on the root
agent. Sub-agents don't need these — the root already sees every turn.
"""

import logging
from typing import Optional

from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmResponse
from google.genai import types

logger = logging.getLogger(__name__)


def log_incoming_request(
    callback_context: CallbackContext,
) -> Optional[types.Content]:
    """
    Log every incoming user turn on the root agent.

    Returning None lets the request proceed normally. If you ever need to
    short-circuit the entire turn (e.g. maintenance mode, rate limit),
    return a Content here instead.
    """
    agent_name = getattr(callback_context, "agent_name", "unknown")

    # Try to extract the latest user message for the log line
    try:
        user_text = ""
        if hasattr(callback_context, "user_content") and callback_context.user_content:
            parts = callback_context.user_content.parts or []
            user_text = " ".join(p.text for p in parts if p.text)
    except Exception:
        user_text = ""

    logger.info(
        "[%s] incoming: %s",
        agent_name,
        user_text[:200] if user_text else "<no text>",
    )

    return None


def log_agent_response(
    callback_context: CallbackContext,
) -> Optional[types.Content]:
    """
    Log the agent's final response for tracing. Never modifies the response.
    """
    agent_name = getattr(callback_context, "agent_name", "unknown")
    logger.info("[%s] turn completed", agent_name)
    return None