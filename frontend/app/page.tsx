"use client";

import Link from "next/link";
import { useUser } from "@clerk/nextjs";
import {
  Bookmark,
  CheckCircle2,
  Film,
  MessageSquareText,
  Sparkles,
  Star,
} from "lucide-react";

const FEATURES = [
  {
    icon: Sparkles,
    title: "Personalized Recommender",
    description:
      "Grounded in your favorite genres, actors, directors, and watch history — never suggests titles you've already seen.",
  },
  {
    icon: Star,
    title: "Verified Film Critic",
    description:
      "Pulls real TMDb ratings, metadata, and audience reviews for deep-dives and side-by-side movie comparisons.",
  },
  {
    icon: Bookmark,
    title: "Smart Watchlist",
    description:
      "Save movies for later through natural chat or the dedicated watchlist view, synced persistently to MongoDB.",
  },
  {
    icon: CheckCircle2,
    title: "Watched History",
    description:
      "Track everything you've seen so your recommendations evolve with your taste over time.",
  },
];

const SAMPLE_PROMPTS = [
  "Recommend a mind-bending sci-fi like Arrival",
  "Compare Dune: Part Two vs Blade Runner 2049",
  "Add Past Lives to my watchlist",
  "Show what's on my watched list",
];

export default function LandingPage() {
  const { isSignedIn } = useUser();

  return (
    <main className="relative flex flex-1 flex-col items-center justify-center overflow-hidden px-6 py-16">
      {/* Ambient glow */}
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 flex items-center justify-center"
      >
        <div className="h-[560px] w-[560px] rounded-full bg-indigo-600/15 blur-[130px]" />
      </div>

      {/* Subtle grid */}
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 bg-[linear-gradient(to_right,rgba(255,255,255,0.03)_1px,transparent_1px),linear-gradient(to_bottom,rgba(255,255,255,0.03)_1px,transparent_1px)] bg-[size:48px_48px]"
      />

      <div className="relative z-10 mx-auto flex w-full max-w-5xl flex-col items-center text-center">
        <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-indigo-500/30 bg-indigo-500/10 px-3.5 py-1.5 text-xs font-medium text-indigo-300">
          <Film className="h-3.5 w-3.5" />
          Multi-Agent Movie Intelligence
        </div>

        <h1 className="mb-5 max-w-3xl text-4xl font-bold tracking-tight text-white sm:text-6xl">
          Your personal AI{" "}
          <span className="bg-gradient-to-r from-indigo-400 to-violet-400 bg-clip-text text-transparent">
            cinema team
          </span>
        </h1>

        <p className="mb-8 max-w-2xl text-base leading-relaxed text-neutral-400 sm:text-lg">
          Chat with specialized AI agents to discover what to watch next,
          compare films with real TMDb reviews, and manage your watchlist and
          watched history in one place.
        </p>

        <div className="mb-14 flex flex-wrap items-center justify-center gap-3">
          {isSignedIn ? (
            <>
              <Link
                href="/home"
                className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-6 py-3 text-sm font-medium text-white shadow-lg shadow-indigo-600/25 transition-colors hover:bg-indigo-500"
              >
                <MessageSquareText className="h-4 w-4" />
                Open CineMate Chat
              </Link>
              <Link
                href="/watchlist"
                className="rounded-xl border border-neutral-800 bg-neutral-900/80 px-5 py-3 text-sm font-medium text-neutral-200 transition-colors hover:border-neutral-700 hover:bg-neutral-800"
              >
                View Watchlist
              </Link>
            </>
          ) : (
            <>
              <Link
                href="/sign-up"
                className="rounded-xl bg-indigo-600 px-6 py-3 text-sm font-medium text-white shadow-lg shadow-indigo-600/25 transition-colors hover:bg-indigo-500"
              >
                Get Started Free
              </Link>
              <Link
                href="/sign-in"
                className="rounded-xl border border-neutral-800 bg-neutral-900/80 px-5 py-3 text-sm font-medium text-neutral-200 transition-colors hover:border-neutral-700 hover:bg-neutral-800"
              >
                Sign In
              </Link>
            </>
          )}
        </div>

        {/* Agent capabilities grid */}
        <div className="grid w-full grid-cols-1 gap-4 text-left sm:grid-cols-2 lg:grid-cols-4">
          {FEATURES.map(({ icon: Icon, title, description }) => (
            <div
              key={title}
              className="rounded-2xl border border-neutral-800/90 bg-neutral-900/50 p-5 backdrop-blur-sm transition-colors hover:border-neutral-700"
            >
              <div className="mb-3 inline-flex h-9 w-9 items-center justify-center rounded-lg bg-indigo-500/15 text-indigo-400">
                <Icon className="h-4 w-4" />
              </div>
              <h2 className="mb-1.5 text-sm font-semibold text-white">
                {title}
              </h2>
              <p className="text-xs leading-relaxed text-neutral-400">
                {description}
              </p>
            </div>
          ))}
        </div>

        {/* Example prompts */}
        <div className="mt-10 flex flex-wrap items-center justify-center gap-2">
          <span className="text-xs font-medium text-neutral-500">
            Try asking:
          </span>
          {SAMPLE_PROMPTS.map((prompt) => (
            <span
              key={prompt}
              className="rounded-full border border-neutral-800 bg-neutral-900/70 px-3 py-1 text-xs text-neutral-300"
            >
              &ldquo;{prompt}&rdquo;
            </span>
          ))}
        </div>
      </div>
    </main>
  );
}
