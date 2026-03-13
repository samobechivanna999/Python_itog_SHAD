from pydantic import BaseModel

from .books import ReturnedBook

__all__ = [
    "SellerCreate",
    "SellerUpdate",
    "SellerResponse",
    "SellerWithBooks",
]


class SellerCreate(BaseModel):
    first_name: str
    last_name: str
    e_mail: str
    password: str


class SellerUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    e_mail: str | None = None


class SellerResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    e_mail: str


class SellerWithBooks(SellerResponse):
    books: list[ReturnedBook]
