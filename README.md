# CineMate

> Your AI-powered movie intelligence platform.

CineMate is a full-stack application that combines a multi-agent AI system with
a persistent personal movie library. Ask for recommendations, get detailed
reviews, manage your watchlist and watched history — all through a conversational
interface powered by a team of specialized AI agents.

---

## ✨ Features

- **Conversational AI** — Chat with a multi-agent system that routes queries to
  the right specialist (recommender, critic, watchlist manager, watched manager)
- **Personalized recommendations** — Grounded in your actual taste profile,
  favorite genres/actors/directors, watch history, and current watchlist
- **Sourced reviews** — Fetches real review content from the web via MCP; never
  invents ratings
- **Persistent chat memory** — Conversations survive server restarts; history is
  replayed from MongoDB into the agent session on reconnect
- **Watchlist & watched tracking** — Add, remove, and browse via chat or UI
- **Secure auth** — Clerk-issued JWTs verified on every backend request
- **Prompt-injection guardrails** — Multi-layer filtering at model and tool level
- **Modern dark UI** — Consistent design system with skeletons, toasts, and
  modal dialogs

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
              │  Next.js 16 · React 19 · Tailwind  │
              │  Clerk auth · Sonner toasts        │
              └──────────────┬─────────────────────┘
                             │  Bearer JWT
                             ▼
              ┌────────────────────────────────────┐
              │            BACKEND                 │
              │  FastAPI · Prisma · Google ADK     │
              │                                    │
              │  ┌──────────────────────────────┐  │
              │  │     Multi-Agent System       │  │
              │  │  ┌──────────┐ ┌──────────┐   │  │
              │  │  │Recommender│ │ Critic   │   │  │
              │  │  └──────────┘ └──────────┘   │  │
              │  │  ┌──────────┐ ┌──────────┐   │  │
              │  │  │Watchlist │ │ Watched  │   │  │
              │  │  └──────────┘ └──────────┘   │  │
              │  └──────────────┬───────────────┘  │
              │                 │                  │
              │      Gemini · TMDb · MCP Fetch     │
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
| Frontend | Next.js 16, React 19, TypeScript, Tailwind CSS v4 |
| Auth | Clerk (JWT sessions + webhooks) |
| Backend | FastAPI, Python 3.12, Uvicorn |
| AI Framework | Google Agent Development Kit (ADK) |
| LLM | Google Gemini (`gemini-3.5-flash-lite`) |
| ORM | Prisma (Python client) |
| Database | MongoDB Atlas |
| External APIs | TMDb (movie metadata), MCP `mcp-server-fetch` (web content) |


---


## 📁 Project Structure

```
cinemate/
├── backend/                FastAPI + agents + Prisma
│   ├── app/
│   │   ├── adk/            ADK runner + session
│   │   ├── agents/         Multi-agent system
│   │   ├── api/            HTTP routes
│   │   ├── auth/           Clerk JWT verification
│   │   ├── db/             Repositories (Prisma)
│   │   ├── guardrails/     Safety callbacks
│   │   ├── schemas/        Pydantic request/response
│   │   ├── services/       Business logic
│   │   ├── tools/          ADK tool definitions
│   │   ├── main.py
│   │   └── models.py
│   ├── prisma/
│   │   └── schema.prisma
│   └── requirements.txt
│
├── frontend/               Next.js app
│   ├── app/
│   │   ├── (protected)/    Auth-gated routes
│   │   ├── sign-in/
│   │   ├── sign-up/
│   │   ├── layout.tsx
│   │   └── page.tsx
│   ├── components/
│   │   ├── chat/           Chat UI
│   │   └── header.tsx
│   ├── lib/                API client + typed wrappers
│   └── package.json
```

---

## 🔐 Authentication Flow

1. User signs in via Clerk on the frontend
2. Frontend obtains a short-lived Clerk session JWT
3. Every API request includes `Authorization: Bearer <jwt>`
4. Backend verifies the JWT against Clerk's JWKS
5. User is looked up (or created) in MongoDB by `clerkId`
6. All subsequent operations use that MongoDB user id

The client **never** sends a `user_id` — the backend derives it from the token.
This eliminates an entire class of impersonation vulnerabilities.

---

## 🤖 Multi-Agent System

| Agent | Responsibility |
|---|---|
| **CineMateDirector** (root) | Routes queries to the right specialist |
| **RecommenderAgent** | Suggestions grounded in user taste + TMDb similarity |
| **CriticAgent** | Reviews, ratings, comparisons — fetches real sources via MCP |
| **WatchlistAgent** | Manages the user's watchlist |
| **WatchedAgent** | Manages the user's watched history |

Agents share a `session.state` but have isolated tool access. Every tool call is
validated by a `before_tool_callback`; every result is sanitized by an
`after_tool_callback`.

---

## 🛡️ Guardrails

| Layer | Location | What it does |
|---|---|---|
| Model | `before_model_callback` | Regex-based prompt-injection filter |
| Tool | `before_tool_callback` | Validates `user_id`, normalizes `title`, length limits |
| Tool | `after_tool_callback` | Truncates oversized MCP fetch responses |
| Agent | `before_agent_callback` | Request logging |

See `backend/app/guardrails/` for implementation.

---

## 📄 License

Private project. All rights reserved.