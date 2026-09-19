from pydantic import BaseModel

class UpdatePreferencesRequest(BaseModel):
    favorite_genres: list[str] | None = None
    favorite_actors: list[str] | None = None
    favorite_directors: list[str] | None = None


class AddGenreRequest(BaseModel):
    genre: str


class AddActorRequest(BaseModel):
    actor: str


class AddDirectorRequest(BaseModel):
    director: str