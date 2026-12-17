import logging
from datetime import datetime, timedelta, timezone
import httpx

from app.config import get_settings
from app.db.movie_cache_repo import (
    get_movie,
    get_movie_by_title,
    save_movie,
)

logger = logging.getLogger(__name__)

_http_client: httpx.AsyncClient | None = None


def get_http_client() -> httpx.AsyncClient:
    global _http_client
    if _http_client is None or _http_client.is_closed:
        _http_client = httpx.AsyncClient(
            timeout=15.0,
            limits=httpx.Limits(max_keepalive_connections=20, max_connections=50),
        )
    return _http_client


async def close_http_client() -> None:
    global _http_client
    if _http_client and not _http_client.is_closed:
        await _http_client.aclose()
        _http_client = None


def _get_api_key() -> str:
    key = get_settings().tmdb_api_key
    if not key:
        raise ValueError("TMDB_API_KEY is not configured.")
    return key


def _get_base_url() -> str:
    return get_settings().tmdb_base_url


def _parse_year(date_str: str | None) -> int | None:
    if not date_str or len(date_str) < 4:
        return None
    try:
        return int(date_str[:4])
    except ValueError:
        return None


def _is_cache_fresh(cached_movie) -> bool:
    if not cached_movie:
        return False
    ttl_days = get_settings().movie_cache_ttl_days
    cached_at = getattr(cached_movie, "cachedAt", None)
    if cached_at is None:
        return False
    if cached_at.tzinfo is None:
        cached_at = cached_at.replace(tzinfo=timezone.utc)
    return datetime.now(timezone.utc) - cached_at < timedelta(days=ttl_days)


async def resolve_movie(title: str) -> dict:
    cached_movie = await get_movie_by_title(title)

    if _is_cache_fresh(cached_movie):
        return {
            "movie_id": cached_movie.movieId,
            "title": cached_movie.title,
            "poster": cached_movie.poster,
            "year": cached_movie.year,
        }

    client = get_http_client()
    response = await client.get(
        f"{_get_base_url()}/search/movie",
        params={
            "api_key": _get_api_key(),
            "query": title,
        },
    )

    response.raise_for_status()
    data = response.json()
    results = data.get("results", [])

    if not results:
        raise ValueError(f"No movie found for '{title}'.")

    movie = results[0]
    movie_id = str(movie["id"])
    movie_title = movie["title"]
    poster = (
        f"https://image.tmdb.org/t/p/w500{movie['poster_path']}"
        if movie.get("poster_path")
        else None
    )
    year = _parse_year(movie.get("release_date"))

    try:
        await save_movie(
            movie_id=movie_id,
            title=movie_title,
            year=year,
            poster=poster,
            raw_response=movie,
        )
    except Exception as e:
        logger.warning(f"Failed to cache movie {movie_id}: {e}")

    return {
        "movie_id": movie_id,
        "title": movie_title,
        "poster": poster,
        "year": year,
    }


async def get_similar_movies(movie_id: str) -> list[dict]:
    client = get_http_client()
    response = await client.get(
        f"{_get_base_url()}/movie/{movie_id}/similar",
        params={
            "api_key": _get_api_key(),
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
            "year": _parse_year(movie.get("release_date")),
        })

    return similar_movies


_TMDB_GENRE_IDS: dict[str, int] = {
    "action": 28,
    "adventure": 12,
    "animation": 16,
    "comedy": 35,
    "crime": 80,
    "documentary": 99,
    "drama": 18,
    "family": 10751,
    "fantasy": 14,
    "history": 36,
    "horror": 27,
    "music": 10402,
    "mystery": 9648,
    "romance": 10749,
    "science fiction": 878,
    "sci-fi": 878,
    "scifi": 878,
    "thriller": 53,
    "war": 10752,
    "western": 37,
}


async def discover_movies(genre: str | None = None) -> list[dict]:
    """
    Fetch trending or genre-filtered movie candidates from TMDb.
    """
    client = get_http_client()
    genre_key = (genre or "").strip().lower()
    genre_id = _TMDB_GENRE_IDS.get(genre_key)

    if genre_id is not None:
        url = f"{_get_base_url()}/discover/movie"
        params = {
            "api_key": _get_api_key(),
            "with_genres": str(genre_id),
            "sort_by": "popularity.desc",
            "vote_count.gte": 50,
        }
    else:
        url = f"{_get_base_url()}/trending/movie/week"
        params = {"api_key": _get_api_key()}

    response = await client.get(url, params=params)
    response.raise_for_status()
    results = response.json().get("results", [])

    return [
        {
            "movie_id": str(movie["id"]),
            "title": movie["title"],
            "poster": (
                f"https://image.tmdb.org/t/p/w500{movie['poster_path']}"
                if movie.get("poster_path")
                else None
            ),
            "year": _parse_year(movie.get("release_date")),
        }
        for movie in results
    ]


async def get_movie_by_id(movie_id: str) -> dict | None:
    cached_movie = await get_movie(movie_id)

    if _is_cache_fresh(cached_movie):
        return {
            "movie_id": cached_movie.movieId,
            "title": cached_movie.title,
            "poster": cached_movie.poster,
            "year": cached_movie.year,
        }

    client = get_http_client()
    response = await client.get(
        f"{_get_base_url()}/movie/{movie_id}",
        params={
            "api_key": _get_api_key(),
        },
    )

    response.raise_for_status()
    movie = response.json()

    poster = (
        f"https://image.tmdb.org/t/p/w500{movie['poster_path']}"
        if movie.get("poster_path")
        else None
    )
    year = _parse_year(movie.get("release_date"))

    try:
        await save_movie(
            movie_id=str(movie["id"]),
            title=movie["title"],
            poster=poster,
            year=year,
            raw_response=movie,
        )
    except Exception as e:
        logger.warning(f"Failed to cache movie {movie_id}: {e}")

    return {
        "movie_id": str(movie["id"]),
        "title": movie["title"],
        "poster": poster,
        "year": year,
    }


async def get_movie_reviews(movie_id: str) -> list[dict]:
    """
    Fetch genuine audience and critic reviews for a movie from TMDb.
    """
    client = get_http_client()
    response = await client.get(
        f"{_get_base_url()}/movie/{movie_id}/reviews",
        params={
            "api_key": _get_api_key(),
        },
    )

    if response.status_code != 200:
        return []

    data = response.json()
    results = data.get("results", [])

    reviews = []
    for r in results[:5]:  # Take top 5 reviews
        author_details = r.get("author_details", {}) or {}
        reviews.append({
            "author": r.get("author", "Anonymous"),
            "content": r.get("content", "").strip(),
            "rating": author_details.get("rating"),
        })

    return reviews


async def get_movie_details_and_reviews(movie_id: str) -> dict:
    """
    Fetch full movie metadata (runtime, genres, ratings, overview) and TMDb reviews.
    """
    client = get_http_client()

    details_res = await client.get(
        f"{_get_base_url()}/movie/{movie_id}",
        params={"api_key": _get_api_key()},
    )
    details = details_res.json() if details_res.status_code == 200 else {}

    reviews = await get_movie_reviews(movie_id)

    genres = [g["name"] for g in details.get("genres", []) if "name" in g]

    return {
        "movie_id": str(details.get("id", movie_id)),
        "title": details.get("title", "Unknown"),
        "year": _parse_year(details.get("release_date")),
        "overview": details.get("overview", ""),
        "genres": genres,
        "vote_average": details.get("vote_average"),
        "vote_count": details.get("vote_count"),
        "runtime": details.get("runtime"),
        "reviews": reviews,
    }
