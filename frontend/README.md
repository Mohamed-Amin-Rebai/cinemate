# CineMate — Frontend

Next.js 16 application for CineMate. Includes Clerk authentication, a
conversational AI interface, and personal movie library management.

---

## 🧰 Stack

- **Next.js 16** (App Router, React 19)
- **TypeScript**
- **Tailwind CSS v4**
- **Clerk** — auth + user profile UI
- **Sonner** — toast notifications
- **react-markdown** — renders AI responses with formatting

---

## 📁 Layout

```
app/
├── (protected)/           Auth-gated routes
│   ├── home/              Chat UI
│   ├── watchlist/         User's watchlist
│   ├── watched/           User's watched history
│   ├── profile/           Account + preferences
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
│   ├── ChatComposer.tsx           Textarea + Send button
│   ├── ChatMessage.tsx            Individual message bubble
│   ├── ConversationSidebar.tsx    Conversation list
│   └── RenameConversationModal.tsx
└── header.tsx                     Top nav

lib/
├── api.ts                 Fetch wrapper with JWT
├── chat.ts                Chat endpoint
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
- A running backend (local or remote)
- Clerk publishable key

### Setup

```bash
cd frontend

npm install

# Configure environment
cp .env.example .env.local
# → fill in NEXT_PUBLIC_API_URL and NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY

npm run dev
```

Frontend is now at http://localhost:3000.


---

## 🔐 Environment Variables

| Variable | Type | Description |
|---|---|---|
| `NEXT_PUBLIC_API_URL` | build-time | Backend URL (must be browser-reachable) |
| `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` | build-time | Clerk publishable key (`pk_test_...` / `pk_live_...`) |

There are no runtime-only env vars for the frontend.

---

## 🎨 Design System

Tokens are defined in `app/globals.css` via Tailwind v4's `@theme`:

| Token | Value | Usage |
|---|---|---|
| `--color-brand` | `#6366f1` | Primary accent (indigo-500) |
| `--color-brand-hover` | `#4f46e5` | Button hover |
| `--color-brand-muted` | `#818cf8` | Secondary text/accent |
| `--color-surface` | `#0a0a0a` | Base background |
| `--color-surface-raised` | `#171717` | Cards, elevated elements |
| `--color-surface-border` | `#262626` | Borders |

**Common patterns:**

- Cards: `rounded-2xl border border-neutral-800 bg-neutral-900/60 p-5`
- Primary button: `rounded-lg bg-indigo-600 px-5 py-2.5 hover:bg-indigo-500`
- Input: `rounded-lg border border-neutral-700 bg-neutral-800 focus:ring-2 focus:ring-indigo-500/30`

---

## 🔗 API Client

`lib/api.ts` is a `fetch` wrapper that:

1. Accepts an optional `getToken` callback (from Clerk's `useAuth()`)
2. Attaches `Authorization: Bearer <token>` when provided
3. Parses FastAPI-style error responses (`detail` as string or Pydantic array)
4. Handles `204 No Content`

**Usage pattern:**

```tsx
const { getToken } = useAuth();
const data = await getWatchlist(getToken);
```

Every lib function follows the same signature: `(getToken, ...args)`.

---

## 🧠 Conversation State

- Current conversation is stored in `sessionStorage` (`cinemate-current-conversation`)
- New tabs start fresh — this is intentional for now
- Conversation list is fetched on mount and after mutations

---

## 🛣️ Routes

| Route | Auth | Description |
|---|---|---|
| `/` | public | Landing page |
| `/sign-in` | public | Clerk sign-in |
| `/sign-up` | public | Clerk sign-up |
| `/home` | 🔒 | Chat UI |
| `/watchlist` | 🔒 | Watchlist management |
| `/watched` | 🔒 | Watched history |
| `/profile` | 🔒 | Account + preferences |

Protected routes are wrapped by `app/(protected)/layout.tsx`, which redirects
unauthenticated users to `/sign-in`.

---

## 🎨 UI Details

- **Skeletons** — every list page shows pulsing placeholders while loading
- **Empty states** — dashed-border cards with helpful hints
- **Toasts** — Sonner for success/error feedback on all mutations
- **Modal** — custom rename-conversation modal
- **Auto-growing textarea** — chat composer grows up to ~10 lines, Enter sends,
  Shift+Enter newlines

---

## 🏗️ Building

```bash
npm run build
npm run start
```
