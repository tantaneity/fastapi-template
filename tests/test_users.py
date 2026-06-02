from httpx import AsyncClient

USERS_URL = "/api/v1/users"


async def test_should_return_201_when_creating_user(client: AsyncClient) -> None:
    response = await client.post(
        USERS_URL, json={"email": "alice@example.com", "name": "Alice"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "alice@example.com"
    assert data["name"] == "Alice"
    assert isinstance(data["id"], int)


async def test_should_return_409_when_email_already_exists(client: AsyncClient) -> None:
    payload = {"email": "dup@example.com", "name": "Bob"}
    await client.post(USERS_URL, json=payload)
    response = await client.post(USERS_URL, json=payload)
    assert response.status_code == 409


async def test_should_return_422_when_email_invalid(client: AsyncClient) -> None:
    response = await client.post(USERS_URL, json={"email": "not-an-email", "name": "X"})
    assert response.status_code == 422


async def test_should_return_user_when_id_exists(client: AsyncClient) -> None:
    created = await client.post(
        USERS_URL, json={"email": "carol@example.com", "name": "Carol"}
    )
    user_id = created.json()["id"]
    response = await client.get(f"{USERS_URL}/{user_id}")
    assert response.status_code == 200
    assert response.json()["id"] == user_id


async def test_should_return_404_when_user_missing(client: AsyncClient) -> None:
    response = await client.get(f"{USERS_URL}/999")
    assert response.status_code == 404


async def test_should_list_created_users(client: AsyncClient) -> None:
    await client.post(USERS_URL, json={"email": "dave@example.com", "name": "Dave"})
    response = await client.get(USERS_URL)
    assert response.status_code == 200
    assert len(response.json()) >= 1


async def test_should_change_name_when_updating_user(client: AsyncClient) -> None:
    created = await client.post(
        USERS_URL, json={"email": "eve@example.com", "name": "Eve"}
    )
    user_id = created.json()["id"]
    response = await client.patch(f"{USERS_URL}/{user_id}", json={"name": "Evelyn"})
    assert response.status_code == 200
    assert response.json()["name"] == "Evelyn"


async def test_should_return_204_and_remove_user_when_deleting(
    client: AsyncClient,
) -> None:
    created = await client.post(
        USERS_URL, json={"email": "frank@example.com", "name": "Frank"}
    )
    user_id = created.json()["id"]
    response = await client.delete(f"{USERS_URL}/{user_id}")
    assert response.status_code == 204
    missing = await client.get(f"{USERS_URL}/{user_id}")
    assert missing.status_code == 404
