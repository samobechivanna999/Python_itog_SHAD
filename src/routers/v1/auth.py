from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.configurations.database import get_async_session
from src.models.sellers import Seller
from src.schemas.auth import TokenRequest, TokenResponse
from src.utils.jwt import create_access_token, decode_access_token
from src.utils.security import verify_password

auth_router = APIRouter(prefix="/token", tags=["auth"])
security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(security)],
) -> dict:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = credentials.credentials
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload


@auth_router.post("/", response_model=TokenResponse)
async def login(
    data: TokenRequest,
    session: Annotated[AsyncSession, Depends(get_async_session)],
):
    result = await session.execute(select(Seller).where(Seller.e_mail == data.email))
    seller = result.scalar_one_or_none()
    if not seller or not verify_password(data.password, seller.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
    access_token = create_access_token(data={"sub": str(seller.id), "email": seller.e_mail})
    return TokenResponse(access_token=access_token)
