import pytest
from fastapi import status

from src.models.sellers import Seller
from src.utils.security import get_password_hash

API_V1_TOKEN_PREFIX = "/api/v1/token"


@pytest.mark.asyncio()
async def test_get_token_success(async_client, db_session):
    seller = Seller(
        first_name="T",
        last_name="T",
        e_mail="token@test.com",
        password=get_password_hash("mypass"),
    )
    db_session.add(seller)
    await db_session.flush()
    response = await async_client.post(
        f"{API_V1_TOKEN_PREFIX}/",
        json={"email": "token@test.com", "password": "mypass"},
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert data.get("token_type") == "bearer"


@pytest.mark.asyncio()
async def test_get_token_wrong_password(async_client, db_session):
    seller = Seller(
        first_name="T",
        last_name="T",
        e_mail="wrong@test.com",
        password=get_password_hash("right"),
    )
    db_session.add(seller)
    await db_session.flush()
    response = await async_client.post(
        f"{API_V1_TOKEN_PREFIX}/",
        json={"email": "wrong@test.com", "password": "wrong"},
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio()
async def test_get_token_unknown_email(async_client):
    response = await async_client.post(
        f"{API_V1_TOKEN_PREFIX}/",
        json={"email": "nonexistent@test.com", "password": "any"},
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
