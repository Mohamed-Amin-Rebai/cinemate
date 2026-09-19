from pydantic import BaseModel

class AddWatchlistRequest(BaseModel):
    movie_id: str
    title: str
    poster: str | None = None
    year: int | None = None


class RemoveWatchlistRequest(BaseModel):
    movie_id: str