"""
CineMate - Safety Guardrails
=============================

ADK callbacks that intercept the agent pipeline at multiple levels.
Import from `app.guardrails` — the package re-exports everything the
agents need.

    before_agent_callback  -> root-level request logging
    before_model_callback  -> prompt injection filter (root agent)
    before_tool_callback   -> validate tool inputs
    after_tool_callback    -> sanitize tool outputs (truncate, validate)
"""

from .injection import input_guardrail
from .model import log_model_response
from .agent import (
    log_incoming_request,
    log_agent_response,
)
from .tools import (
    make_before_tool_guardrail,
    make_after_tool_guardrail,
    make_multi_before_tool_guardrail,
    make_multi_after_tool_guardrail,
    watchlist_tool_guardrail,
    watched_tool_guardrail,
    recommender_before_tool,
    recommender_after_tool,
    critic_before_tool,
    critic_after_tool,
)

__all__ = [
    # model
    "input_guardrail",
    "log_model_response",
    # agent
    "log_incoming_request",
    "log_agent_response",
    # tool factories
    "make_before_tool_guardrail",
    "make_after_tool_guardrail",
    "make_multi_before_tool_guardrail",
    "make_multi_after_tool_guardrail",
    # tool instances
    "watchlist_tool_guardrail",
    "watched_tool_guardrail",
    "recommender_before_tool",
    "recommender_after_tool",
    "critic_before_tool",
    "critic_after_tool",
]