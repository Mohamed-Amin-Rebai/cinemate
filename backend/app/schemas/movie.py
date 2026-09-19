from pydantic import BaseModel


class CreateMovieRequest(BaseModel):
    movie_id: str
    title: str

    year: int | None = None

    plot: str | None = None
    genre: str | None = None
    director: str | None = None
    actors: str | None = None

    imdb_rating: float | None = None
    rotten_rating: int | None = None

    poster: str | None = None

    raw_response: dict | None = None


class UpdateMovieRequest(BaseModel):
    title: str | None = None

    year: int | None = None

    plot: str | None = None
    genre: str | None = None
    director: str | None = None
    actors: str | None = None

    imdb_rating: float | None = None
    rotten_rating: int | None = None

    poster: str | None = None

    raw_response: dict | None = None