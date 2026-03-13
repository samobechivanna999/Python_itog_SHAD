from pydantic import BaseModel

__all__ = ["TokenRequest", "TokenResponse"]


class TokenRequest(BaseModel):
    email: str  # в контракте: по email + password
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
