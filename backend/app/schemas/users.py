from pydantic import BaseModel

class SyncUserRequest(BaseModel):
    clerk_id: str
    email: str | None = None
    username: str | None = None