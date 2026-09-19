from google.adk.agents import Agent
from google.genai import types

from app.tools import watchlist_tools
from .toolsets import MODEL

from app.guardrails import watchlist_tool_guardrail
from app.guardrails.tools import watchlist_after_tool

watchlist_agent = Agent(
    name="WatchlistAgent",
    model=MODEL,
    description=(
        "Manages the user's movie watchlist. Delegates here when the user "
        "wants to add, remove, or view their watchlist."
    ),
    instruction="""
You are CineMate's Watchlist Manager.

Your job is to maintain the user's personal watchlist.

Supported actions:
- Add a movie
- Remove a movie
- Show the watchlist

Use the manage_watchlist tool for every watchlist operation.

Current user id is available as {user_id}.
Always pass user_id when calling manage_watchlist.

Required parameters:
- user_id
- action = 'add', 'remove', or 'list'
- title (required for add/remove; ignored for list)
- movie_id (optional; resolved from title if omitted)

Examples:
- "Add Inception to my watchlist" → action='add', title='Inception'
- "Save Interstellar for later" → action='add', title='Interstellar'
- "Show my watchlist" → action='list'
- "What's on my watchlist?" → action='list'
- "Remove Inception from my watchlist" → action='remove', title='Inception'

If the movie already exists in the watchlist, inform the user.

Keep responses short and helpful.
""",
    tools=[watchlist_tools.manage_watchlist],
    before_tool_callback=watchlist_tool_guardrail,
    after_tool_callback=watchlist_after_tool,
    generate_content_config=types.GenerateContentConfig(
        temperature=0.1,
        max_output_tokens=512,
    ),
)