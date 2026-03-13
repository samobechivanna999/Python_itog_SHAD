__all__ = ["SellerService"]

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.models.sellers import Seller
from src.schemas.sellers import SellerCreate, SellerUpdate
from src.utils.security import get_password_hash


class SellerService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_seller(self, data: SellerCreate) -> Seller:
        existing = await self.session.execute(select(Seller).where(Seller.e_mail == data.e_mail))
        if existing.scalar_one_or_none():
            raise ValueError("Seller with this e_mail already exists")
        seller = Seller(
            first_name=data.first_name,
            last_name=data.last_name,
            e_mail=data.e_mail,
            password=get_password_hash(data.password),
        )
        self.session.add(seller)
        await self.session.flush()
        return seller

    async def get_all_sellers(self) -> list[Seller]:
        result = await self.session.execute(select(Seller))
        return list(result.scalars().all())

    async def get_seller_by_id(self, seller_id: int) -> Seller | None:
        return await self.session.get(Seller, seller_id)

    async def get_seller_with_books(self, seller_id: int) -> Seller | None:
        result = await self.session.execute(
            select(Seller).where(Seller.id == seller_id).options(selectinload(Seller.books))
        )
        return result.scalar_one_or_none()

    async def update_seller(self, seller_id: int, data: SellerUpdate) -> Seller | None:
        seller = await self.session.get(Seller, seller_id)
        if not seller:
            return None
        if data.first_name is not None:
            seller.first_name = data.first_name
        if data.last_name is not None:
            seller.last_name = data.last_name
        if data.e_mail is not None:
            seller.e_mail = data.e_mail
        await self.session.flush()
        return seller

    async def delete_seller(self, seller_id: int) -> bool:
        seller = await self.session.get(Seller, seller_id)
        if seller:
            await self.session.delete(seller)
            return True
        return False
