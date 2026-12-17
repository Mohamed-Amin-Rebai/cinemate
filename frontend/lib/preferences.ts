import { apiFetch, type GetToken } from "./api";

export type Preferences = {
  favoriteGenres: string[];
  favoriteActors: string[];
  favoriteDirectors: string[];
};

export function getPreferences(
  getToken: GetToken,
) {
  return apiFetch<Preferences>("/preferences/", {
    getToken,
  });
}

export function addGenre(
  getToken: GetToken,
  genre: string,
) {
  return apiFetch("/preferences/genre", {
    method: "POST",
    body: JSON.stringify({ genre }),
    getToken,
  });
}

export function removeGenre(
  getToken: GetToken,
  genre: string,
) {
  return apiFetch(`/preferences/genre/${encodeURIComponent(genre)}`, {
    method: "DELETE",
    getToken,
  });
}

export function addActor(
  getToken: GetToken,
  actor: string,
) {
  return apiFetch("/preferences/actor", {
    method: "POST",
    body: JSON.stringify({ actor }),
    getToken,
  });
}

export function removeActor(
  getToken: GetToken,
  actor: string,
) {
  return apiFetch(`/preferences/actor/${encodeURIComponent(actor)}`, {
    method: "DELETE",
    getToken,
  });
}

export function addDirector(
  getToken: GetToken,
  director: string,
) {
  return apiFetch("/preferences/director", {
    method: "POST",
    body: JSON.stringify({ director }),
    getToken,
  });
}

export function removeDirector(
  getToken: GetToken,
  director: string,
) {
  return apiFetch(`/preferences/director/${encodeURIComponent(director)}`, {
    method: "DELETE",
    getToken,
  });
}