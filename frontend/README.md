# CineMate — Frontend

Next.js 16 application for CineMate. Includes Clerk authentication, a streaming
conversational AI interface, and personal movie library management.

---

## 🧰 Stack

- **Next.js 16** (App Router, React 19)
- **TypeScript**
- **Tailwind CSS v4**
- **Clerk** — auth + user profile UI
- **Sonner** — toast notifications
- **react-markdown** — renders AI responses with formatting
- **Lucide React** — icons
- **Vitest** — unit testing

---

## 📁 Layout

```
app/
├── (protected)/           Auth-gated routes
│   ├── home/              Streaming chat UI + conversation sidebar
│   ├── watchlist/         User's watchlist
│   ├── watched/           User's watched history
│   ├── profile/           Account + taste preferences
│   ├── error.tsx          Error boundary
│   └── layout.tsx         Protected layout (auth gate)
├── sign-in/               Clerk sign-in
├── sign-up/               Clerk sign-up
├── layout.tsx             Root layout (ClerkProvider, Header, Toaster)
├── page.tsx               Landing page
├── not-found.tsx          404
├── icon.png               Favicon
└── globals.css            Tailwind + design tokens

components/
├── chat/
│   ├── ChatComposer.tsx           Auto-growing textarea + Send button
│   ├── ChatMessage.tsx            Individual message bubble
│   ├── ConversationSidebar.tsx    Conversation list
│   └── RenameConversationModal.tsx
└── header.tsx                     Top nav

lib/
├── __tests__/             Vitest unit tests (api.test.ts, chat.test.ts)
├── api.ts                 Fetch wrapper with Clerk JWT
├── chat.ts                Chat + SSE streaming client
├── conversations.ts       Conversation CRUD
├── preferences.ts         User preferences
├── types.ts               Shared TS types
├── watched.ts             Watched list
└── watchlist.ts           Watchlist
```

---

## 🚀 Local Development

### Prerequisites

- Node.js 20+
- A running CineMate backend (local or remote)
- Clerk publishable key

### Setup

```bash
cd frontend

npm install

# Configure .env.local with:
# NEXT_PUBLIC_API_URL=http://localhost:8000
# NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_test_...

npm run dev
```

Frontend is available at `http://localhost:3000`.

### Tests & Type Check

```bash
npm test          # Run Vitest unit tests
npx tsc --noEmit  # TypeScript check
npm run lint      # ESLint
```

---

## 🔐 Environment Variables

| Variable | Type | Description |
|---|---|---|
| `NEXT_PUBLIC_API_URL` | build-time | Backend URL (must be browser-reachable) |
| `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` | build-time | Clerk publishable key (`pk_test_...` / `pk_live_...`) |

---

## 🛣️ Routes

| Route | Auth | Description |
|---|---|---|
| `/` | public | Landing page |
| `/sign-in` | public | Clerk sign-in |
| `/sign-up` | public | Clerk sign-up |
| `/home` | 🔒 | Streaming chat UI |
| `/watchlist` | 🔒 | Watchlist management |
| `/watched` | 🔒 | Watched history |
| `/profile` | 🔒 | Account + preferences |

Protected routes are wrapped by `app/(protected)/layout.tsx`, which redirects
unauthenticated users to `/sign-in`.

---

## 🏗️ Building

```bash
npm run build
npm run start
```
