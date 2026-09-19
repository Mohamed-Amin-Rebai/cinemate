"use client";

import Link from "next/link";
import { UserButton, useUser } from "@clerk/nextjs";

export function Header() {
  const { isLoaded, isSignedIn } = useUser();

  if (!isLoaded) {
    return null;
  }

  return (
    <header className="sticky top-0 z-50 flex items-center justify-between border-b border-neutral-800 bg-neutral-950/80 px-6 py-4 backdrop-blur-md">
      <Link
        href="/"
        className="text-xl font-bold tracking-tight text-white transition-colors hover:text-indigo-400"
      >
        Cine<span className="text-indigo-400">Mate</span>
      </Link>

      {!isSignedIn ? (
        <div className="flex items-center gap-3">
          <Link
            href="/sign-in"
            className="rounded-lg px-4 py-2 text-sm font-medium text-neutral-300 transition-colors hover:bg-neutral-800 hover:text-white"
          >
            Sign In
          </Link>
          <Link
            href="/sign-up"
            className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white shadow-sm transition-colors hover:bg-indigo-500"
          >
            Sign Up
          </Link>
        </div>
      ) : (
        <div className="flex items-center gap-1">
          <nav className="flex items-center gap-1">
            <Link
              href="/home"
              className="rounded-lg px-4 py-2 text-sm font-medium text-neutral-300 transition-colors hover:bg-neutral-800 hover:text-white"
            >
              Home
            </Link>
            <Link
              href="/watched"
              className="rounded-lg px-4 py-2 text-sm font-medium text-neutral-300 transition-colors hover:bg-neutral-800 hover:text-white"
            >
              Watched
            </Link>
            <Link
              href="/watchlist"
              className="rounded-lg px-4 py-2 text-sm font-medium text-neutral-300 transition-colors hover:bg-neutral-800 hover:text-white"
            >
              Watchlist
            </Link>
            <Link
              href="/profile"
              className="rounded-lg px-4 py-2 text-sm font-medium text-neutral-300 transition-colors hover:bg-neutral-800 hover:text-white"
            >
              Profile
            </Link>
          </nav>

          <div className="ml-4 flex items-center border-l border-neutral-800 pl-4">
            <UserButton
              appearance={{
                elements: {
                  avatarBox:
                    "h-9 w-9 ring-2 ring-neutral-700 hover:ring-indigo-500 transition-all",
                },
              }}
            />
          </div>
        </div>
      )}
    </header>
  );
}