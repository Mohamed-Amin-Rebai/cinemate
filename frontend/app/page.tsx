"use client";

import Link from "next/link";
import { useUser } from "@clerk/nextjs";

export default function LandingPage() {
  const { isSignedIn } = useUser();

  return (
    <main className="relative flex min-h-[calc(100vh-64px)] flex-col items-center justify-center overflow-hidden px-6 text-center">
      {/* Ambient glow background */}
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 flex items-center justify-center"
      >
        <div className="h-[600px] w-[600px] rounded-full bg-indigo-600/20 blur-[120px]" />
      </div>

      {/* Subtle grid overlay */}
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 bg-[linear-gradient(to_right,rgba(255,255,255,0.03)_1px,transparent_1px),linear-gradient(to_bottom,rgba(255,255,255,0.03)_1px,transparent_1px)] bg-[size:48px_48px]"
      />

      <div className="relative z-10 flex flex-col items-center">
        <h1 className="mb-4 text-5xl font-bold tracking-tight text-white sm:text-6xl">
          Cine<span className="text-indigo-400">Mate</span>
        </h1>

        <p className="mb-8 max-w-2xl text-lg leading-relaxed text-neutral-400">
          Your AI-powered movie intelligence platform. Discover movies, build
          watchlists, track watched films, get personalized recommendations,
          and chat with an AI movie expert.
        </p>

        {!isSignedIn ? (
          <div className="flex gap-4">
            <Link
              href="/sign-up"
              className="rounded-lg bg-indigo-600 px-6 py-3 text-sm font-medium text-white shadow-lg shadow-indigo-600/20 transition-colors hover:bg-indigo-500"
            >
              Get Started
            </Link>
          </div>
        ) : (
          <div className="flex gap-4">
            <Link
              href="/home"
              className="rounded-lg bg-indigo-600 px-6 py-3 text-sm font-medium text-white shadow-lg shadow-indigo-600/20 transition-colors hover:bg-indigo-500"
            >
              Get Started
            </Link>
          </div>
        )}
      </div>
    </main>
  );
}