from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.configurations.database import get_async_session
from src.routers.v1.auth import get_current_user
from src.schemas.sellers import SellerCreate, SellerResponse, SellerUpdate, SellerWithBooks
from src.services import SellerService

sellers_router = APIRouter(prefix="/seller", tags=["sellers"])

DBSession = Annotated[AsyncSession, Depends(get_async_session)]


@sellers_router.post("/", response_model=SellerResponse, status_code=status.HTTP_201_CREATED)
async def create_seller(data: SellerCreate, session: DBSession):
    try:
        seller = await SellerService(session).create_seller(data)
    except ValueError as e:
        if "already exists" in str(e):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
        raise
    return SellerResponse(id=seller.id, first_name=seller.first_name, last_name=seller.last_name, e_mail=seller.e_mail)


@sellers_router.get("/", response_model=list[SellerResponse])
async def get_sellers(session: DBSession):
    sellers = await SellerService(session).get_all_sellers()
    return [SellerResponse(id=s.id, first_name=s.first_name, last_name=s.last_name, e_mail=s.e_mail) for s in sellers]


@sellers_router.get("/{seller_id}", response_model=SellerWithBooks)
async def get_seller_by_id(
    seller_id: int,
    session: DBSession,
    _user: Annotated[dict, Depends(get_current_user)],
):
    seller = await SellerService(session).get_seller_with_books(seller_id)
    if not seller:
        return Response(status_code=status.HTTP_404_NOT_FOUND)
    books_data = [
        {"id": b.id, "title": b.title, "author": b.author, "year": b.year, "pages": b.pages, "seller_id": b.seller_id}
        for b in seller.books
    ]
    return SellerWithBooks(
        id=seller.id,
        first_name=seller.first_name,
        last_name=seller.last_name,
        e_mail=seller.e_mail,
        books=books_data,
    )


@sellers_router.put("/{seller_id}", response_model=SellerResponse)
async def update_seller(seller_id: int, data: SellerUpdate, session: DBSession):
    seller = await SellerService(session).update_seller(seller_id, data)
    if not seller:
        return Response(status_code=status.HTTP_404_NOT_FOUND)
    return SellerResponse(id=seller.id, first_name=seller.first_name, last_name=seller.last_name, e_mail=seller.e_mail)


@sellers_router.delete("/{seller_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_seller(seller_id: int, session: DBSession):
    deleted = await SellerService(session).delete_seller(seller_id)
    if not deleted:
        return Response(status_code=status.HTTP_404_NOT_FOUND)
