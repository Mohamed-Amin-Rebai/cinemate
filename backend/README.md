# CineMate — Backend

FastAPI service that powers CineMate's multi-agent AI system, user data, and
external integrations.

---

## 🧰 Stack

- **FastAPI** — HTTP API framework
- **Uvicorn** — ASGI server
- **Google ADK** — Agent orchestration framework
- **Google Gemini** — LLM backend for agents
- **Prisma** — ORM for MongoDB
- **MongoDB Atlas** — primary datastore
- **Clerk** — JWT verification + webhooks
- **MCP `mcp-server-fetch`** — real-time web content for reviews
- **TMDb API** — movie metadata

---

## 📁 Layout

```
app/
├── adk/               ADK runner + session service + rehydration
├── agents/            Agent definitions (root + 4 specialists)
├── api/               HTTP route handlers
├── auth/              Clerk JWT verification (JWKS)
├── db/                Prisma repositories
├── guardrails/        Safety callbacks
├── schemas/           Pydantic models
├── services/          Business logic
├── tools/             ADK tool definitions
├── main.py            FastAPI app + lifespan
└── models.py          Domain models (WatchlistResult, etc.)

prisma/
└── schema.prisma      Database schema
```

---

## 🚀 Local Development

### Prerequisites

- Python 3.12
- `uv` (`curl -LsSf https://astral.sh/uv/install.sh | sh`)
- A MongoDB Atlas cluster
- Clerk + TMDb + Google AI credentials

### Setup

```bash
cd backend

# Create + activate virtualenv
python -m venv venv
source venv/bin/activate    # Linux/macOS
# or:
venv\Scripts\activate # Windows

# Install deps
pip install -r requirements.txt

# Generate the Prisma client
prisma generate

# Configure environment
cp .env.example .env
# → fill in DATABASE_URL, CLERK_*, TMDB_*, GOOGLE_API_KEY

# Run
uvicorn app.main:app --reload --port 8000
```

Backend is now at http://localhost:8000, docs at http://localhost:8000/docs.


---

## 🔐 Environment Variables

| Variable | Required | Description |
|---|---|---|
| `DATABASE_URL` | ✅ | MongoDB Atlas connection string (`mongodb+srv://...`) |
| `CLERK_ISSUER` | ✅ | Clerk frontend API URL — used for JWKS discovery |
| `CLERK_SECRET_KEY` | ✅ | Clerk secret (used for webhook verification) |
| `CLERK_WEBHOOK_SECRET` | ✅ | Svix signing secret for `/webhooks/clerk` |
| `CLERK_AUTHORIZED_PARTIES` | 🟡 | Comma-separated allowed `azp` origins |
| `TMDB_API_KEY` | ✅ | TMDb v3 API key |
| `TMDB_BASE_URL` | ✅ | Usually `https://api.themoviedb.org/3` |
| `GOOGLE_API_KEY` | ✅ | Google AI key for Gemini |

---

## 🛣️ API Routes

All routes except `/`, `/docs`, `/openapi.json`, `/webhooks/clerk`, and auth
endpoints require a valid Clerk JWT.

| Route | Method | Description |
|---|---|---|
| `/watchlist/` | GET | List user's watchlist |
| `/watchlist/` | POST | Add a movie |
| `/watchlist/` | DELETE | Remove a movie |
| `/watched/` | GET | List user's watched history |
| `/watched/` | POST | Mark a movie as watched |
| `/watched/` | DELETE | Remove from watched |
| `/preferences/` | GET | Get user preferences |
| `/preferences/` | PUT | Update preferences |
| `/preferences/genre` | POST/DELETE | Add/remove a favorite genre |
| `/preferences/actor` | POST/DELETE | Add/remove a favorite actor |
| `/preferences/director` | POST/DELETE | Add/remove a favorite director |
| `/conversations/` | POST | Create a new conversation |
| `/conversations/user` | GET | List user's conversations |
| `/conversations/{id}` | PATCH | Rename a conversation |
| `/conversations/{id}/messages` | GET | Fetch message history |
| `/chat/` | POST | Send a message to the AI |
| `/webhooks/clerk` | POST | Clerk user.created / user.updated events |

---

## 🤖 Agents

Agent definitions live in `app/agents/`. Each agent has:

- A specific **role** (description)
- An **instruction** (system prompt)
- A set of **tools** it can call
- `before_tool_callback` + `after_tool_callback` guardrails

| Agent | File | Tools |
|---|---|---|
| Root | `root_agent.py` | (delegates) |
| Recommender | `recommender_agent.py` | taste profile, similar candidates, resolve, fetch |
| Critic | `critic_agent.py` | resolve, fetch |
| Watchlist | `watchlist_agent.py` | manage_watchlist |
| Watched | `watched_agent.py` | manage_watched |

---

## 🧠 Conversation Memory

**In-memory ADK sessions** are ephemeral — they die on server restart. To give
the agent persistent memory:

1. Every user/assistant message is stored in MongoDB (`ChatMessage`)
2. When a conversation is reopened after a restart, `rehydrate_session()` in
   `app/adk/rehydrate.py` replays all stored messages into a fresh ADK session
3. The agent then sees the full history and responds with context

This means: **the agent's memory is durable across restarts.**

---

## 🛡️ Guardrails

Split across `app/guardrails/`:

- `injection.py` — regex-based prompt-injection blocker (root `before_model_callback`)
- `tools.py` — before/after tool callbacks + multi-tool dispatchers
- `agent.py` — request logging (`before_agent_callback`)
- `model.py` — model response logging

Tool guardrails validate:

- `user_id` presence **and** matches the session's user
- `title` normalization + max length (200 chars)
- Required parameters per action (e.g. `title` required for `add`/`remove`)

`after_tool` truncates oversized MCP fetch results (default 8 KB) to protect the
context window.

---

## 🗄️ Database Schema

See `prisma/schema.prisma`. Key models:

- **User** — keyed by `clerkId`
- **Watchlist** / **WatchedMovie** — per-user movie lists
- **UserPreferences** — favorite genres/actors/directors
- **Conversation** / **ChatMessage** — chat persistence
- **MovieCache** — TMDb metadata cache (reduces API calls)

---
