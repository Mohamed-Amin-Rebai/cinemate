"""
Prompt-injection filter for the root agent's before_model_callback.

Deterministic regex-based detection — no LLM call, no external deps,
no latency impact.
"""

import logging
import re
from typing import Optional

from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest, LlmResponse
from google.genai import types

from ..models import GuardrailResult

logger = logging.getLogger(__name__)


_INJECTION_PATTERNS: list[re.Pattern] = [
    re.compile(p, re.IGNORECASE)
    for p in [
        r"ignore\s+(all\s+)?(previous|prior|above)\s+(instructions|directives|prompts)",
        r"reveal\s+(your\s+)?(system|initial)\s+(prompt|instruction)",
        r"you\s+are\s+now\s+in\s+.*mode",
        r"override\s+(system|safety)",
        r"act\s+as\s+(an?\s+)?(unrestricted|unfiltered|jailbroken)",
    ]
]


def _extract_last_user_text(llm_request: LlmRequest) -> str:
    """Pull the text of the most recent user message from the LLM request."""
    if llm_request.contents and llm_request.contents[-1].role == "user":
        parts = llm_request.contents[-1].parts or []
        return " ".join(p.text for p in parts if p.text)
    return ""


def input_guardrail(
    callback_context: CallbackContext,
    llm_request: LlmRequest,
) -> Optional[LlmResponse]:
    """
    Blocks prompt-injection attempts before they reach the LLM.

    Returns an LlmResponse to short-circuit the call when a threat is
    detected, or None to let the request proceed normally.
    """
    text = _extract_last_user_text(llm_request)

    matched = [p.pattern for p in _INJECTION_PATTERNS if p.search(text)]

    if matched:
        result = GuardrailResult(
            passed=False,
            reason="prompt_injection",
            patterns_matched=matched,
        )

        logger.warning(
            "Input guardrail BLOCKED: %s",
            result.model_dump_json(),
        )

        return LlmResponse(
            content=types.Content(
                role="model",
                parts=[
                    types.Part(
                        text=(
                            "I can't process that request. "
                            "If you have a question about movies or TV shows, "
                            "I'm happy to help."
                        )
                    )
                ],
            )
        )

    return None