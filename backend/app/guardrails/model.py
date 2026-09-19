"""
Model-level callbacks beyond input_guardrail.

`after_model_callback` lets you post-process the LLM's raw output before
it returns to the agent. Useful for stripping accidental markdown fences,
enforcing max length, or redacting PII. Currently a pass-through.
"""

import logging
from typing import Optional

from google.adk.models import LlmResponse
from google.genai import types

logger = logging.getLogger(__name__)


def log_model_response(
    callback_context,
    llm_response: LlmResponse,
) -> Optional[LlmResponse]:
    """
    Log token usage if available. Returns None to leave the response
    untouched.
    """
    usage = getattr(llm_response, "usage_metadata", None)
    if usage:
        logger.info(
            "model response: prompt=%s, output=%s, total=%s",
            getattr(usage, "prompt_token_count", "?"),
            getattr(usage, "candidates_token_count", "?"),
            getattr(usage, "total_token_count", "?"),
        )
    return None