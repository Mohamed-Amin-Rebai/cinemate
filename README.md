# CineMate

> Your AI-powered movie intelligence platform.

CineMate is a full-stack application that combines a multi-agent AI system with
a persistent personal movie library. Ask for recommendations, get detailed
reviews, compare titles, and manage your watchlist and watched history — all
through a streaming conversational interface powered by specialized AI agents.

---

## ✨ Features

- **Multi-agent orchestration** — `CineMateDirector` routes requests to
  specialist agents (`RecommenderAgent`, `CriticAgent`, `WatchlistAgent`,
  `WatchedAgent`) with shared `session.state` (`output_key`).
- **Token-by-token SSE streaming** — Live streaming responses via Google ADK
  `RunConfig(streaming_mode=StreamingMode.SSE)`.
- **Personalized recommendations** — Grounded in your taste profile (favorite
  genres, actors, directors), watched history, and watchlist using TMDb
  similar/discover/trending endpoints; automatically excludes seen/saved titles.
- **Sourced reviews & comparisons** — Pulls verified TMDb ratings, metadata, and
  audience reviews; never invents ratings or cast details.
- **Durable chat memory** — Conversations are persisted in MongoDB and
  rehydrated (up to the last 40 messages) into ADK sessions across restarts.
- **Watchlist & watched tracking** — Manage movies via chat or dedicated UI
  pages, backed by MongoDB Atlas & Prisma.
- **Secure auth & webhooks** — Clerk JWT verification (`CLERK_JWT_KEY` / JWKS,
  `iss` + `azp` enforcement), `ToolContext.state["user_id"]` isolation, Svix
  webhook verification (`user.created`, `user.updated`, `user.deleted`), and
  sliding-window rate limiting.
- **Multi-layer guardrails** — Prompt-injection filtering on user input and
  external tool outputs, tool input validation, and response truncation.

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                          USER BROWSER                                │
└────────────────────────────────┬─────────────────────────────────────┘
                                 │
                                 ▼
              ┌────────────────────────────────────┐
              │           FRONTEND                 │
              │  Next.js 16 · React 19 · TS        │
              │  Tailwind CSS v4 · Clerk auth      │
              └──────────────┬─────────────────────┘
                             │  Authorization: Bearer <jwt>
                             ▼
              ┌────────────────────────────────────┐
              │            BACKEND                 │
              │  FastAPI · Prisma · Google ADK     │
              │                                    │
              │  ┌──────────────────────────────┐  │
              │  │  CineMateDirector (root)     │  │
              │  │  ┌───────────┐ ┌──────────┐  │  │
              │  │  │Recommender│ │  Critic  │  │  │
              │  │  └───────────┘ └──────────┘  │  │
              │  │  ┌───────────┐ ┌──────────┐  │  │
              │  │  │ Watchlist │ │ Watched  │  │  │
              │  │  └───────────┘ └──────────┘  │  │
              │  └──────────────────────────────┘  │
              │                                    │
              │        Gemini API · TMDb API       │
              └──────────────┬─────────────────────┘
                             │
                             ▼
              ┌────────────────────────────────────┐
              │      MongoDB Atlas (Prisma)        │
              │  Users · Watchlists · Watched      │
              │  Conversations · Chat Messages     │
              │  Movie Cache · User Preferences    │
              └────────────────────────────────────┘
```

---

## 🧰 Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 16, React 19, TypeScript, Tailwind CSS v4, Vitest |
| Auth | Clerk (JWT sessions + Svix-verified webhooks) |
| Backend | FastAPI, Python 3.12, Uvicorn, Pytest |
| AI Framework | Google Agent Development Kit (ADK) |
| LLM | Google Gemini (configured via `GEMINI_MODEL` in `.env`) |
| ORM & Database | Prisma (Python client) + MongoDB Atlas |
| Movie Data | TMDb v3 API (metadata, ratings, reviews, discover, similar) |

---

## 🚀 Quick Start

See [backend/README.md](./backend/README.md) and
[frontend/README.md](./frontend/README.md) for full environment variable tables
and setup details.

```bash
# 1. Backend
cd backend
python -m venv venv
venv\Scripts\activate            # Windows (or: source venv/bin/activate)
pip install -r requirements.txt
prisma generate
# Create .env with DATABASE_URL, CLERK_*, TMDB_*, GOOGLE_API_KEY, GEMINI_MODEL
uvicorn app.main:app --reload --port 8000

# 2. Frontend (in a second terminal)
cd frontend
npm install
# Create .env.local with NEXT_PUBLIC_API_URL and NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY
npm run dev
```

### Running Tests

```bash
# Backend
cd backend && pytest -v

# Frontend
cd frontend && npm test
```

---

## 📁 Project Structure

```
cinemateai/
├── backend/                FastAPI + Google ADK + Prisma
│   ├── app/
│   │   ├── adk/            ADK runner, session manager, history rehydration
│   │   ├── agents/         Multi-agent system (root + 4 specialists)
│   │   ├── api/            HTTP route handlers (chat, lists, preferences, webhooks)
│   │   ├── auth/           Clerk JWT verification (CLERK_JWT_KEY / JWKS)
│   │   ├── db/             Prisma repositories
│   │   ├── guardrails/     Safety callbacks (injection, tool, model, agent)
│   │   ├── middleware/     Sliding-window rate limiter
│   │   ├── schemas/        Pydantic request/response schemas
│   │   ├── services/       Business logic + TMDb integration
│   │   ├── tools/          ADK tool definitions
│   │   ├── config.py       Centralized Pydantic Settings
│   │   ├── main.py         FastAPI app, health probes, CORS, lifespan
│   │   └── models.py       Domain models
│   ├── prisma/schema.prisma
│   ├── tests/
│   └── requirements.txt
│
└── frontend/               Next.js 16 app
    ├── app/
    │   ├── (protected)/    Auth-gated routes (home, watchlist, watched, profile)
    │   ├── sign-in/        Clerk sign-in page
    │   ├── sign-up/        Clerk sign-up page
    │   ├── layout.tsx
    │   └── page.tsx        Landing page
    ├── components/         Header + chat UI components
    └── lib/                Typed API clients, SSE streaming, Vitest tests
```

---

## 📄 License

Open source under the [MIT License](./LICENSE).

**Author:** Mohamed Amin Rebai
