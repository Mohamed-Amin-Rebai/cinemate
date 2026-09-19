import { apiFetch, type GetToken } from "./api";
import type { Movie } from "./types";

export function getWatchlist(
  getToken: GetToken,
) {
  return apiFetch<{
    count: number;
    movies: Movie[];
  }>("/watchlist/", {
    getToken,
  });
}

export function addToWatchlist(
  getToken: GetToken,
  movie: {
    movie_id: string;
    title: string;
    poster?: string;
    year?: number;
  },
) {
  return apiFetch("/watchlist/", {
    method: "POST",
    body: JSON.stringify(movie),
    getToken,
  });
}

export function removeFromWatchlist(
  getToken: GetToken,
  movieId: string,
) {
  return apiFetch("/watchlist/", {
    method: "DELETE",
    body: JSON.stringify({
      movie_id: movieId,
    }),
    getToken,
  });
}