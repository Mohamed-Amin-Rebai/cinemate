import { apiFetch, type GetToken } from "./api";
import type { WatchedMovie } from "./types";

export function getWatched(
  getToken: GetToken,
) {
  return apiFetch<{
    count: number;
    movies: WatchedMovie[];
  }>("/watched/", {
    getToken,
  });
}

export function removeFromWatched(
  getToken: GetToken,
  movieId: string,
) {
  return apiFetch("/watched/", {
    method: "DELETE",
    body: JSON.stringify({
      movie_id: movieId,
    }),
    getToken,
  });
}

export function addToWatched(
  getToken: GetToken,
  data: {
    movie_id: string;
    title: string;
    poster?: string;
    year?: number;
    rating?: number;
    review?: string;
  },
) {
  return apiFetch("/watched/", {
    method: "POST",
    body: JSON.stringify(data),
    getToken,
  });
}