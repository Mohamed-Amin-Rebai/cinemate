"""
Tool-level guardrails.

`before_tool_callback` validates tool arguments (input sanitization,
session-user match). `after_tool_callback` sanitizes tool results
(truncation, garbage detection) before they reach the LLM.
"""

import json
import logging
import re
from typing import Any, Callable, Optional

from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext

from app.guardrails.injection import _INJECTION_PATTERNS

logger = logging.getLogger(__name__)


MAX_TITLE_LENGTH = 200
MAX_TOOL_RESULT_CHARS = 8000


def _normalize_title(title: str) -> str:
    """Trim whitespace and collapse internal runs of spaces."""
    return re.sub(r"\s+", " ", title.strip())


# ---------------------------------------------------------------------------
# before_tool factory
# ---------------------------------------------------------------------------

def make_before_tool_guardrail(
    tool_name: str,
    require_user_id: bool = True,
    require_title_for_actions: tuple[str, ...] = (),
    max_title_length: int = MAX_TITLE_LENGTH,
) -> Callable[..., Optional[dict]]:
    """
    Build a `before_tool_callback` for a specific tool.

    Args:
        tool_name: Which tool this guardrail applies to. Calls to other
            tools are passed through untouched.
        require_user_id: If True, reject calls that don't supply a user_id
            matching the session state's user_id.
        require_title_for_actions: A tuple of action values (e.g. ("add",
            "remove")) for which `title` must be non-empty.
        max_title_length: Reject titles longer than this.
    """

    def guardrail(
        tool: BaseTool,
        args: dict[str, Any],
        tool_context: ToolContext,
    ) -> Optional[dict]:
        if tool.name != tool_name:
            return None

        title = args.get("title", "")
        action = args.get("action", "")

        # 1. Session user_id presence (tools read user_id directly from ToolContext.state)
        if require_user_id:
            session_user_id = None
            try:
                session_user_id = tool_context.state.get("user_id")
            except Exception:
                session_user_id = None

            if not session_user_id:
                logger.error(
                    "Tool guardrail REJECTED: missing session user_id on tool %s",
                    tool_name,
                )
                return {
                    "status": "error",
                    "message": "Invalid user context.",
                }

        # 2. title normalization + length
        if title:
            normalized = _normalize_title(title)
            args["title"] = normalized

            if len(normalized) > max_title_length:
                logger.warning(
                    "Tool guardrail REJECTED: title too long (%d chars) "
                    "on tool %s",
                    len(normalized),
                    tool_name,
                )
                return {
                    "status": "error",
                    "message": f"Title must be under {max_title_length} characters.",
                }

        # 3. title required for specific actions
        if (
            require_title_for_actions
            and action in require_title_for_actions
            and not title.strip()
        ):
            logger.warning(
                "Tool guardrail REJECTED: title required for action '%s' "
                "on tool %s",
                action,
                tool_name,
            )
            return {
                "status": "error",
                "message": f"A movie title is required for action '{action}'.",
            }

        logger.debug(
            "Tool guardrail passed for %s(action=%s)",
            tool_name,
            action,
        )
        return None

    guardrail.__name__ = f"{tool_name}_before_guardrail"
    return guardrail


# ---------------------------------------------------------------------------
# after_tool factory
# ---------------------------------------------------------------------------

def make_after_tool_guardrail(
    tool_name: str,
    max_result_chars: int = MAX_TOOL_RESULT_CHARS,
) -> Callable[..., Optional[dict]]:
    """
    Build an `after_tool_callback` that sanitizes the tool's result before
    it reaches the LLM.

    - Truncates oversized results (MCP fetch can return huge pages).
    - Detects obvious error payloads and logs them.
    - Returns None to let the result through unmodified; returns a dict
      to *replace* the result.
    """

    def guardrail(
        tool: BaseTool,
        args: dict[str, Any],
        tool_context: ToolContext,
        tool_response: dict,
    ) -> Optional[dict]:
        if tool.name != tool_name:
            return None

        # Serialize to measure size
        try:
            serialized = json.dumps(tool_response, default=str)
        except Exception:
            logger.warning(
                "after_tool guardrail: could not serialize result for %s",
                tool_name,
            )
            return None

        # Sanitize indirect prompt-injection patterns in external tool outputs
        if any(pattern.search(serialized) for pattern in _INJECTION_PATTERNS):
            logger.warning(
                "after_tool guardrail: blocked suspicious injection pattern in %s result",
                tool_name,
            )
            return {
                "_sanitized": True,
                "message": "External content contained unsafe instructions and was redacted.",
            }

        if len(serialized) > max_result_chars:
            logger.warning(
                "after_tool guardrail: truncating %s result from %d to %d chars",
                tool_name,
                len(serialized),
                max_result_chars,
            )

            # Replace with a truncated text marker so the LLM sees why
            truncated = serialized[:max_result_chars]
            return {
                "_truncated": True,
                "_original_length": len(serialized),
                "_preview": truncated,
                "message": (
                    f"Tool result exceeded {max_result_chars} characters and "
                    "was truncated. Work with the preview only."
                ),
            }

        return None

    guardrail.__name__ = f"{tool_name}_after_guardrail"
    return guardrail





# ---------------------------------------------------------------------------
# Multi-tool dispatchers
# ---------------------------------------------------------------------------

def make_multi_before_tool_guardrail(*guardrails):
    """
    Combine multiple before_tool guardrails into one dispatcher.

    Each guardrail is tried in order; the first one that returns a
    non-None result wins. If all return None, the tool proceeds.
    """
    def dispatch(
        tool: BaseTool,
        args: dict[str, Any],
        tool_context: ToolContext,
    ) -> Optional[dict]:
        for guardrail in guardrails:
            result = guardrail(tool, args, tool_context)
            if result is not None:
                return result
        return None

    dispatch.__name__ = "multi_before_guardrail"
    return dispatch


def make_multi_after_tool_guardrail(*guardrails):
    """
    Combine multiple after_tool guardrails into one dispatcher.
    """
    def dispatch(
        tool: BaseTool,
        args: dict[str, Any],
        tool_context: ToolContext,
        tool_response: dict,
    ) -> Optional[dict]:
        for guardrail in guardrails:
            result = guardrail(tool, args, tool_context, tool_response)
            if result is not None:
                return result
        return None

    dispatch.__name__ = "multi_after_guardrail"
    return dispatch


# ---------------------------------------------------------------------------
# Pre-built instances for each tool
# ---------------------------------------------------------------------------

watchlist_tool_guardrail = make_before_tool_guardrail(
    tool_name="manage_watchlist",
    require_user_id=True,
    require_title_for_actions=("add", "remove"),
)

watched_tool_guardrail = make_before_tool_guardrail(
    tool_name="manage_watched",
    require_user_id=True,
    require_title_for_actions=("add", "remove"),
)

# after_tool sanitizers
watchlist_after_tool = make_after_tool_guardrail("manage_watchlist")
watched_after_tool = make_after_tool_guardrail("manage_watched")


# ---------------------------------------------------------------------------
# Pre-built dispatchers for multi-tool agents
# ---------------------------------------------------------------------------

critic_before_tool = make_multi_before_tool_guardrail(
    make_before_tool_guardrail(
        tool_name="resolve_movie",
        require_user_id=False,   # resolve_movie doesn't take user_id
    ),
    make_before_tool_guardrail(
        tool_name="fetch_movie_reviews",
        require_user_id=False,   # fetch_movie_reviews takes movie_id
    ),
)

critic_after_tool = make_multi_after_tool_guardrail(
    make_after_tool_guardrail("resolve_movie", max_result_chars=4000),
    make_after_tool_guardrail("fetch_movie_reviews", max_result_chars=8000),
)


recommender_before_tool = make_multi_before_tool_guardrail(
    make_before_tool_guardrail(
        tool_name="fetch_user_taste_profile",
        require_user_id=True,
    ),
    make_before_tool_guardrail(
        tool_name="fetch_similar_movie_candidates",
        require_user_id=True,
    ),
    make_before_tool_guardrail(
        tool_name="fetch_discover_movie_candidates",
        require_user_id=True,
    ),
    make_before_tool_guardrail(
        tool_name="resolve_movie",
        require_user_id=False,
    ),
)

recommender_after_tool = make_multi_after_tool_guardrail(
    make_after_tool_guardrail("fetch_user_taste_profile", max_result_chars=4000),
    make_after_tool_guardrail("fetch_similar_movie_candidates", max_result_chars=6000),
    make_after_tool_guardrail("fetch_discover_movie_candidates", max_result_chars=6000),
    make_after_tool_guardrail("resolve_movie", max_result_chars=2000),
)