"use client";

import { useEffect, useState } from "react";
import { useAuth } from "@clerk/nextjs";
import { toast } from "sonner";
import type { Movie } from "@/lib/types";

import {
  getWatchlist,
  removeFromWatchlist,
} from "@/lib/watchlist";

import {
  addToWatched,
} from "@/lib/watched";

export default function WatchlistPage() {
  const { getToken } = useAuth();
  const [movies, setMovies] = useState<Movie[]>([]);
  const [loading, setLoading] = useState(true);

  const loadMovies = async () => {
    setLoading(true);
    try {
      const data = await getWatchlist(getToken);
      setMovies(data.movies);
    } catch (error) {
      console.error(error);
      toast.error("Failed to load watchlist");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadMovies();
  }, []);

  const handleRemove = async (movieId: string) => {
  try {
    await removeFromWatchlist(getToken, movieId);
    await loadMovies();
    toast.success("Removed from watchlist");
  } catch (error) {
    console.error(error);
    toast.error("Failed to remove movie");
  }
};

  const handleMarkWatched = async (movie: Movie) => {
  try {
    await addToWatched(getToken, {
      movie_id: movie.movieId,
      title: movie.title,
      poster: movie.poster,
      year: movie.year,
    });

    await removeFromWatchlist(getToken, movie.movieId);
    await loadMovies();
    toast.success(`${movie.title} marked as watched`);
  } catch (error) {
    console.error(error);
    toast.error("Failed to mark as watched");
  }
};

  return (
    <div className="w-full">
      <div className="mb-8 flex items-baseline justify-between">
        <h1 className="text-3xl font-bold tracking-tight text-white sm:text-4xl">
          Watchlist
        </h1>
        {!loading && movies.length > 0 && (
          <span className="text-sm font-medium text-neutral-500">
            {movies.length} {movies.length === 1 ? "movie" : "movies"}
          </span>
        )}
      </div>

      {loading ? (
        <div className="space-y-3">
          {[0, 1, 2].map((i) => (
            <div
              key={i}
              className="flex items-center gap-4 rounded-xl border border-neutral-800 bg-neutral-900/60 p-4"
            >
              <div className="h-20 w-14 shrink-0 animate-pulse rounded-lg bg-neutral-800" />
              <div className="flex-1 space-y-2">
                <div className="h-4 w-1/3 animate-pulse rounded bg-neutral-800" />
                <div className="h-3 w-16 animate-pulse rounded bg-neutral-800" />
              </div>
              <div className="h-9 w-24 animate-pulse rounded-lg bg-neutral-800" />
            </div>
          ))}
        </div>
      ) : movies.length === 0 ? (
        <div className="flex flex-col items-center justify-center rounded-2xl border border-dashed border-neutral-800 bg-neutral-900/40 px-6 py-20 text-center">
          <p className="text-lg font-medium text-neutral-300">Your watchlist is empty</p>
          <p className="mt-1 text-sm text-neutral-500">Movies you add will show up here.</p>
        </div>
      ) : (
        <div className="space-y-3">
          {movies.map((movie) => (
            <div
              key={movie.id}
              className="group flex items-center justify-between gap-4 rounded-xl border border-neutral-800 bg-neutral-900/60 p-4 transition-colors hover:border-neutral-700 hover:bg-neutral-900"
            >
              <div className="flex min-w-0 items-center gap-4">
                {movie.poster && (
                  <img
                    src={movie.poster}
                    alt={movie.title}
                    className="h-20 w-14 shrink-0 rounded-lg object-cover shadow-md shadow-black/40 ring-1 ring-neutral-800"
                  />
                )}

                <div className="min-w-0">
                  <h2 className="truncate text-base font-semibold text-white">
                    {movie.title}
                  </h2>
                  <p className="text-sm text-neutral-400">
                    {movie.year}
                  </p>
                </div>
              </div>

              <div className="flex shrink-0 gap-2">
                <button
                  onClick={() =>
                    handleMarkWatched(
                      movie,
                    )
                  }
                  className="rounded-lg bg-indigo-600 px-3.5 py-2 text-sm font-medium text-white shadow-sm transition-colors hover:bg-indigo-500"
                >
                  Watched
                </button>

                <button
                  onClick={() =>
                    handleRemove(
                      movie.movieId,
                    )
                  }
                  className="rounded-lg border border-neutral-700 bg-neutral-800/60 px-3.5 py-2 text-sm font-medium text-neutral-300 transition-colors hover:border-red-500/40 hover:bg-red-500/10 hover:text-red-400"
                >
                  Remove
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}