# CineMate — Backend

FastAPI service powering CineMate's multi-agent AI system, Clerk authentication,
TMDb integrations, and MongoDB persistence.

---

## 🧰 Stack

- **FastAPI** — HTTP API + SSE streaming
- **Uvicorn** — ASGI server (single-worker by design for `InMemorySessionService`)
- **Google ADK** — Multi-agent orchestration (`RunConfig` SSE streaming)
- **Google Gemini** — LLM backend (configured via `GEMINI_MODEL` in `.env`)
- **Prisma + MongoDB Atlas** — ORM and primary datastore
- **Clerk + Svix** — JWT verification (`CLERK_JWT_KEY` / JWKS) & signed webhooks
- **TMDb v3 API** — Movie metadata, ratings, reviews, discover, and similar titles

---

## 📁 Layout

```
app/
├── adk/               ADK runner, InMemorySessionService, history rehydration
├── agents/            Agent definitions (root + 4 specialists) & toolsets
├── api/               HTTP routes (chat, conversations, watchlist, watched, preferences, webhooks)
├── auth/              Clerk JWT verification (RS256, iss, azp, nbf/iat/exp)
├── db/                Prisma repositories
├── guardrails/        Agent, model, and tool callbacks (injection + sanitization)
├── middleware/        Sliding-window rate limiter
├── schemas/           Pydantic request/response schemas
├── services/          Business logic + TMDb API client with MovieCache TTL
├── tools/             ADK tools reading user_id from ToolContext.state
├── config.py          Centralized Pydantic Settings
├── main.py            FastAPI app, /health & /ready probes, CORS, lifespan
└── models.py          Domain models

prisma/
└── schema.prisma      MongoDB schema (User, Watchlist, WatchedMovie, UserPreferences, Conversation, ChatMessage, MovieCache)

tests/                 Pytest unit tests (auth, webhooks, rate limiting, health, cache TTL, rehydration)
```

---

## 🚀 Local Development

### Prerequisites

- Python 3.12
- A MongoDB Atlas cluster
- Clerk, TMDb, and Google AI API credentials

### Setup

```bash
cd backend

# Create + activate virtualenv
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux/macOS

# Install pinned dependencies
pip install -r requirements.txt

# Generate Prisma client
prisma generate

# Configure .env (see Environment Variables below)
uvicorn app.main:app --reload --port 8000
```

API docs are available at `http://localhost:8000/docs`.

### Tests

```bash
pytest -v
```

---

## 🔐 Environment Variables

| Variable | Required | Description |
|---|---|---|
| `DATABASE_URL` | ✅ | MongoDB Atlas connection string (`mongodb+srv://...`) |
| `CLERK_ISSUER` | ✅ | Clerk issuer URL (used for `iss` check & JWKS discovery) |
| `CLERK_JWT_KEY` | 🟡 | Static Clerk PEM public key (skips JWKS network call when set) |
| `CLERK_AUTHORIZED_PARTIES` | 🟡 | Comma-separated allowed `azp` origins |
| `CLERK_WEBHOOK_SECRET` | ✅ | Svix signing secret for `/webhooks/clerk` |
| `TMDB_API_KEY` | ✅ | TMDb v3 API key |
| `TMDB_BASE_URL` | 🟡 | TMDb base URL (default: `https://api.themoviedb.org/3`) |
| `MOVIE_CACHE_TTL_DAYS` | 🟡 | MovieCache TTL in days (default: `7`) |
| `GOOGLE_API_KEY` | ✅ | Google AI key for Gemini |
| `GEMINI_MODEL` | ✅ | Gemini model ID (e.g. `gemini-3.5-flash-lite` or `gemini-3.8-flash`) |
| `CORS_ORIGINS` | 🟡 | Comma-separated allowed CORS origins (default: `http://localhost:3000`) |
| `RATE_LIMIT_CHAT_PER_MINUTE` | 🟡 | Per-caller chat limit per minute (default: `20`) |
| `RATE_LIMIT_API_PER_MINUTE` | 🟡 | Per-caller API limit per minute (default: `120`) |

---

## 🛣️ API Routes

All routes except `/health`, `/ready`, `/docs`, `/openapi.json`, and `/webhooks/clerk`
require `Authorization: Bearer <clerk-jwt>`.

| Route | Method | Description |
|---|---|---|
| `/health` | GET | Liveness probe |
| `/ready` | GET | Readiness probe (verifies MongoDB connectivity) |
| `/watchlist/` | GET / POST | List or add a movie |
| `/watchlist/{movie_id}` | DELETE | Remove a movie from watchlist |
| `/watched/` | GET / POST | List or mark a movie as watched |
| `/watched/{movie_id}` | DELETE | Remove a movie from watched history |
| `/preferences/` | GET / PUT | Get or replace user preferences |
| `/preferences/genre` | POST / DELETE | Add or remove a favorite genre |
| `/preferences/actor` | POST / DELETE | Add or remove a favorite actor |
| `/preferences/director` | POST / DELETE | Add or remove a favorite director |
| `/conversations/` | POST | Create a new conversation |
| `/conversations/user` | GET | List user's conversations |
| `/conversations/{id}` | PATCH / DELETE | Rename or delete a conversation |
| `/conversations/{id}/messages` | GET | Fetch message history |
| `/chat/stream` | POST | Stream AI response via SSE (`RunConfig`) |
| `/chat/` | POST | Non-streaming AI response |
| `/webhooks/clerk` | POST | Svix-verified `user.created`, `user.updated`, and `user.deleted` sync |

---

## 🤖 Agents & Guardrails

| Agent | File | Output Key | Tools |
|---|---|---|---|
| `CineMateDirector` (root) | `root_agent.py` | — | Delegates to sub-agents |
| `CriticAgent` | `critic_agent.py` | `last_review` | `resolve_movie`, `fetch_movie_reviews` |
| `RecommenderAgent` | `recommender_agent.py` | `last_recommendations` | `fetch_user_taste_profile`, `fetch_similar_movie_candidates`, `fetch_discover_movie_candidates`, `resolve_movie` |
| `WatchlistAgent` | `watchlist_agent.py` | `last_watchlist_action` | `manage_watchlist` |
| `WatchedAgent` | `watched_agent.py` | `last_watched_action` | `manage_watched` |

- **Session-bound `user_id`:** Tools read `user_id` directly from `ToolContext.state["user_id"]` (never from LLM arguments).
- **Guardrails:** `before_agent_callback` & `after_agent_callback` (request/turn logging), `before_model_callback` (prompt-injection filter) & `after_model_callback` (token usage logging), `before_tool_callback` (session context + title validation), and `after_tool_callback` (injection sanitization + 8 KB truncation).
- **Durable Memory:** `rehydrate_session()` replays up to the last 40 `ChatMessage` records from MongoDB when a session is not in memory.
