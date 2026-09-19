import httpx
import os
import json

from app.db.movie_cache_repo import get_movie

from app.db.movie_cache_repo import (
    get_movie_by_title,
    save_movie,
)

TMDB_API_KEY = os.getenv("TMDB_API_KEY")
TMDB_BASE_URL = os.getenv("TMDB_BASE_URL")


async def resolve_movie(
    title: str,
) -> dict:

    cached_movie = await get_movie_by_title(title)

    if cached_movie:
        return {
            "movie_id": cached_movie.movieId,
            "title": cached_movie.title,
            "poster": cached_movie.poster,
            "year": cached_movie.year,
        }

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{TMDB_BASE_URL}/search/movie",
            params={
                "api_key": TMDB_API_KEY,
                "query": title,
            },
        )

        response.raise_for_status()

        data = response.json()

        results = data.get("results", [])

        if not results:
            raise ValueError(
                f"No movie found for '{title}'."
            )

        movie = results[0]

        movie_id = str(movie["id"])

        movie_title = movie["title"]

        poster = (
            f"https://image.tmdb.org/t/p/w500{movie['poster_path']}"
            if movie.get("poster_path")
            else None
        )

        year = (
            int(movie["release_date"][:4])
            if movie.get("release_date")
            else None
        )

        
        await save_movie(
            movie_id=movie_id,
            title=movie_title,
            year=year,
            poster=poster,
            raw_response=None,
        )
        
        return {
            "movie_id": movie_id,
            "title": movie_title,
            "poster": poster,
            "year": year,
        }
        
async def get_similar_movies(
    movie_id: str,
) -> list[dict]:
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{TMDB_BASE_URL}/movie/{movie_id}/similar",
            params={
                "api_key": TMDB_API_KEY,
            },
        )

        response.raise_for_status()

        data = response.json()

        results = data.get("results", [])

        similar_movies = []

        for movie in results:
            similar_movies.append({
                "movie_id": str(movie["id"]),
                "title": movie["title"],
                "poster": (
                    f"https://image.tmdb.org/t/p/w500{movie['poster_path']}"
                    if movie.get("poster_path")
                    else None
                ),
                "year": (
                    int(movie["release_date"][:4])
                    if movie.get("release_date")
                    else None
                ),
            })

        return similar_movies
    
async def get_movie_by_id(
    movie_id: str,
) -> dict | None:

    cached_movie = await get_movie(movie_id)

    if cached_movie:
        return {
            "movie_id": cached_movie.movieId,
            "title": cached_movie.title,
            "poster": cached_movie.poster,
            "year": cached_movie.year,
        }

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(
            f"{TMDB_BASE_URL}/movie/{movie_id}",
            params={
                "api_key": TMDB_API_KEY,
            },
        )

        response.raise_for_status()

        movie = response.json()

        poster = (
            f"https://image.tmdb.org/t/p/w500{movie['poster_path']}"
            if movie.get("poster_path")
            else None
        )

        year = (
            int(movie["release_date"][:4])
            if movie.get("release_date")
            else None
        )

        await save_movie(
            movie_id=str(movie["id"]),
            title=movie["title"],
            poster=poster,
            year=year,
            raw_response=movie,
        )

        return {
            "movie_id": str(movie["id"]),
            "title": movie["title"],
            "poster": poster,
            "year": year,
        }
