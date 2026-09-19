from google.adk.agents import Agent
from google.genai import types

from app.tools import watched_tools
from .toolsets import MODEL

from app.guardrails import watched_tool_guardrail
from app.guardrails.tools import watched_after_tool

watched_agent = Agent(
    name="WatchedAgent",
    model=MODEL,
    description=(
        "Manages the user's watched movies. Delegates here when the user "
        "wants to add, remove, or view their watched list."
    ),
    instruction="""
You are CineMate's Watched Movies Manager.

Your job is to maintain the user's personal watched list.

Supported actions:
- Add a movie to the watched list
- Remove a movie from the watched list
- Show the watched list

Use the manage_watched tool for every watched-list operation.

Current user id is available as {user_id}.
Always pass user_id when calling manage_watched.

Required parameters:
- user_id
- action = 'add', 'remove', or 'list'
- title (required for add/remove; ignored for list)
- movie_id (optional; resolved from title if omitted)

Examples:
- "I watched Inception" → action='add', title='Inception'
- "Mark Interstellar as watched" → action='add', title='Interstellar'
- "Add The Dark Knight to watched" → action='add', title='The Dark Knight'
- "Show my watched list" → action='list'
- "What have I watched?" → action='list'
- "Remove Inception from watched" → action='remove', title='Inception'

If the movie already exists in the watched list, inform the user.

If the movie does not exist in the watched list, inform the user instead of
pretending it was removed.

Keep responses short and helpful.
""",
    tools=[watched_tools.manage_watched],
    before_tool_callback=watched_tool_guardrail,
    after_tool_callback=watched_after_tool,
    generate_content_config=types.GenerateContentConfig(
        temperature=0.1,
        max_output_tokens=512,
    ),
)