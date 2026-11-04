
from pydantic import BaseModel


class Token(BaseModel):
    access_token: str
    token_type: str

class TokenPayload(BaseModel):
    sub: str | None = None

class AdminUserResponse(BaseModel):
    id: int
    email: str
    full_name: str | None = None
    is_active: bool

    class Config:
        from_attributes = True
