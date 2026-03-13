import pytest
from fastapi import status

from src.models.books import Book
from src.models.sellers import Seller
from src.utils.security import get_password_hash

API_V1_SELLER_PREFIX = "/api/v1/seller"


@pytest.mark.asyncio()
async def test_create_seller(async_client):
    data = {
        "first_name": "Max",
        "last_name": "Bekaryukov",
        "e_mail": "max@example.com",
        "password": "secret123",
    }
    response = await async_client.post(f"{API_V1_SELLER_PREFIX}/", json=data)
    assert response.status_code == status.HTTP_201_CREATED
    body = response.json()
    assert body["first_name"] == "Max"
    assert body["last_name"] == "Bekaryukov"
    assert body["e_mail"] == "max@example.com"
    assert "password" not in body
    assert "id" in body


@pytest.mark.asyncio()
async def test_create_seller_duplicate_email(async_client, db_session):
    seller = Seller(
        first_name="A",
        last_name="B",
        e_mail="dup@test.com",
        password=get_password_hash("p"),
    )
    db_session.add(seller)
    await db_session.flush()
    data = {
        "first_name": "Other",
        "last_name": "User",
        "e_mail": "dup@test.com",
        "password": "other",
    }
    response = await async_client.post(f"{API_V1_SELLER_PREFIX}/", json=data)
    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.asyncio()
async def test_get_sellers_list(async_client, db_session):
    s1 = Seller(
        first_name="A", last_name="B", e_mail="a@b.com", password=get_password_hash("p")
    )
    s2 = Seller(
        first_name="C", last_name="D", e_mail="c@d.com", password=get_password_hash("p")
    )
    db_session.add_all([s1, s2])
    await db_session.flush()
    response = await async_client.get(f"{API_V1_SELLER_PREFIX}/")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 2
    for item in data:
        assert "password" not in item
        assert "id" in item and "first_name" in item and "last_name" in item and "e_mail" in item


@pytest.mark.asyncio()
async def test_get_seller_by_id_requires_auth(async_client, db_session):
    seller = Seller(
        first_name="X",
        last_name="Y",
        e_mail="x@y.com",
        password=get_password_hash("p"),
    )
    db_session.add(seller)
    await db_session.flush()
    response = await async_client.get(f"{API_V1_SELLER_PREFIX}/{seller.id}")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio()
async def test_get_seller_by_id_with_token(async_client, seller_and_token):
    seller, token = seller_and_token
    response = await async_client.get(
        f"{API_V1_SELLER_PREFIX}/{seller.id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == seller.id
    assert data["first_name"] == seller.first_name
    assert data["last_name"] == seller.last_name
    assert data["e_mail"] == seller.e_mail
    assert "password" not in data
    assert "books" in data
    assert isinstance(data["books"], list)


@pytest.mark.asyncio()
async def test_get_seller_by_id_with_books(async_client, db_session, seller_and_token):
    seller, token = seller_and_token
    book = Book(
        title="Clean Code",
        author="Robert Martin",
        year=2022,
        pages=22,
        seller_id=seller.id,
    )
    db_session.add(book)
    await db_session.flush()
    response = await async_client.get(
        f"{API_V1_SELLER_PREFIX}/{seller.id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data["books"]) == 1
    assert data["books"][0]["title"] == "Clean Code"
    assert data["books"][0]["seller_id"] == seller.id


@pytest.mark.asyncio()
async def test_get_seller_by_id_not_found(async_client, seller_and_token):
    _, token = seller_and_token
    response = await async_client.get(
        f"{API_V1_SELLER_PREFIX}/99999",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio()
async def test_update_seller(async_client, db_session):
    seller = Seller(
        first_name="Old",
        last_name="Name",
        e_mail="old@test.com",
        password=get_password_hash("p"),
    )
    db_session.add(seller)
    await db_session.flush()
    response = await async_client.put(
        f"{API_V1_SELLER_PREFIX}/{seller.id}",
        json={"first_name": "New", "last_name": "Surname"},
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["first_name"] == "New"
    assert data["last_name"] == "Surname"
    assert data["e_mail"] == "old@test.com"
    assert "password" not in data


@pytest.mark.asyncio()
async def test_update_seller_not_found(async_client):
    response = await async_client.put(
        f"{API_V1_SELLER_PREFIX}/99999",
        json={"first_name": "X"},
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio()
async def test_delete_seller(async_client, db_session):
    seller = Seller(
        first_name="Del",
        last_name="User",
        e_mail="del@test.com",
        password=get_password_hash("p"),
    )
    db_session.add(seller)
    await db_session.flush()
    sid = seller.id
    response = await async_client.delete(f"{API_V1_SELLER_PREFIX}/{sid}")
    assert response.status_code == status.HTTP_204_NO_CONTENT
    from sqlalchemy import select
    check = await db_session.get(Seller, sid)
    assert check is None


@pytest.mark.asyncio()
async def test_delete_seller_cascades_books(async_client, db_session):
    seller = Seller(
        first_name="S",
        last_name="S",
        e_mail="cascade@test.com",
        password=get_password_hash("p"),
    )
    db_session.add(seller)
    await db_session.flush()
    book = Book(
        title="B", author="A", year=2022, pages=1, seller_id=seller.id
    )
    db_session.add(book)
    await db_session.flush()
    bid = book.id
    response = await async_client.delete(f"{API_V1_SELLER_PREFIX}/{seller.id}")
    assert response.status_code == status.HTTP_204_NO_CONTENT
    check_book = await db_session.get(Book, bid)
    assert check_book is None


@pytest.mark.asyncio()
async def test_delete_seller_not_found(async_client):
    response = await async_client.delete(f"{API_V1_SELLER_PREFIX}/99999")
    assert response.status_code == status.HTTP_404_NOT_FOUND
