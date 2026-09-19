"""
CineMate - Pydantic Models
=================================

Structured data models used across tools and guardrails.
"""

from enum import Enum

from pydantic import BaseModel, Field


class ListAction(str, Enum):
    """Valid watchlist and watched list operations."""

    ADD = "add"
    REMOVE = "remove"
    LIST = "list"


class WatchlistResult(BaseModel):
    """Structured result from a watchlist operation."""

    status: str = Field(
        description="Operation result: added, removed, listed, error"
    )
    title: str | None = Field(
        default=None,
        description="Movie title acted upon",
    )
    watchlist: list[str] = Field(
        default_factory=list,
        description="Current watchlist contents",
    )
    count: int = Field(
        default=0,
        description="Number of items in watchlist",
    )
    message: str | None = Field(
        default=None,
        description="Human-readable detail",
    )

class WatchedResult(BaseModel):
    """Structured result from a watched list operation."""

    status: str = Field(
        description="Operation result: added, removed, listed, error"
    )
    title: str | None = Field(
        default=None,
        description="Movie title acted upon",
    )
    watched_list: list[str] = Field(
        default_factory=list,
        description="Current watched list contents",
    )
    count: int = Field(
        default=0,
        description="Number of items in watched list",
    )
    message: str | None = Field(
        default=None,
        description="Human-readable detail",
    )


class GuardrailResult(BaseModel):
    """Outcome of a guardrail check."""

    passed: bool = Field(
        description="Whether the check passed",
    )
    reason: str | None = Field(
        default=None,
        description="Why it was blocked, if applicable",
    )
    patterns_matched: list[str] = Field(
        default_factory=list,
        description="Patterns that triggered",
    )
    
class MovieRecommendation(BaseModel):
    movie_id: str
    title: str
    poster: str | None = None
    year: int | None = None
    reason: str | None = None