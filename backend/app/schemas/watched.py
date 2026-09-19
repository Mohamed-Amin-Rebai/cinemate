from pydantic import BaseModel

class AddWatchedRequest(BaseModel):
    movie_id: str
    title: str
    poster: str | None = None
    year: int | None = None
    rating: float | None = None
    review: str | None = None


class RemoveWatchedRequest(BaseModel):
    movie_id: str