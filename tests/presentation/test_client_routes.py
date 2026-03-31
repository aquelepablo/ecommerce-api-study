import pytest
from fastapi.testclient import TestClient

from app.infrastructure import cart_repository, client_repository
from app.infrastructure.database import carts_db, clients_db


@pytest.fixture(autouse=True)
def reset_client_state() -> None:
    clients_db.clear()
    client_repository._id_counter = 0


def reset_cart_state() -> None:
    carts_db.clear()
    cart_repository._id_counter = 0


def _valid_client_payload() -> dict[str, str]:
    return {
        "name": "João Silva",
        "email": "email@test.com",
        "tax_number": "123ABC123456",
    }


def test_list_clients_returns_empty_list_when_no_clients_exist(
    api_client: TestClient,
) -> None:
    get_response = api_client.get("/v1/clients/")

    assert get_response.status_code == 200
    assert get_response.json() == []


def test_create_client_returns_201_and_created_client(
    api_client: TestClient,
) -> None:
    post_response = api_client.post("/v1/clients/", json=_valid_client_payload())

    client_data = post_response.json()

    assert post_response.status_code == 201
    assert client_data["id"] == 1
    assert client_data["name"] == "João Silva"
    assert client_data["email"] == "email@test.com"
    assert client_data["tax_number"] == "123ABC123456"


def test_create_client_also_creates_cart_for_client(
    api_client: TestClient,
) -> None:
    reset_cart_state()

    client_post_response = api_client.post("/v1/clients/", json=_valid_client_payload())
    client_id = client_post_response.json()["id"]

    cart_get_response = api_client.get(f"/v1/cart/{client_id}")
    cart_data = cart_get_response.json()

    assert client_post_response.status_code == 201
    assert cart_get_response.status_code == 200
    assert cart_data["client_id"] == client_id
    assert cart_data["id"] == 1
    assert cart_data["items"] == []
    assert cart_data["total_price"] == 0.0


def test_get_client_returns_404_when_client_does_not_exist(
    api_client: TestClient,
) -> None:
    get_response = api_client.get("/v1/clients/999")

    assert get_response.status_code == 404
    assert get_response.json() == {
        "error": "client_not_found",
        "message": "Cliente não encontrado.",
        "status_code": 404,
    }


def test_get_client_returns_200_when_client_exists(api_client: TestClient) -> None:
    post_response = api_client.post("/v1/clients/", json=_valid_client_payload())
    client_id = post_response.json()["id"]

    get_response = api_client.get(f"/v1/clients/{client_id}")

    assert get_response.status_code == 200
    assert get_response.json() == post_response.json()


def test_delete_client_returns_404_when_client_does_not_exist(
    api_client: TestClient,
) -> None:
    delete_response = api_client.delete("/v1/clients/999")

    assert delete_response.status_code == 404
    assert delete_response.json() == {
        "error": "client_not_found",
        "message": "Cliente não encontrado.",
        "status_code": 404,
    }


def test_delete_client_returns_204_and_client_is_no_longer_available(
    api_client: TestClient,
) -> None:
    created_response = api_client.post("/v1/clients/", json=_valid_client_payload())
    client_id = created_response.json()["id"]

    response = api_client.delete(f"/v1/clients/{client_id}")

    assert response.status_code == 204

    get_response = api_client.get(f"/v1/clients/{client_id}")

    assert get_response.status_code == 404
    assert get_response.json() == {
        "error": "client_not_found",
        "message": "Cliente não encontrado.",
        "status_code": 404,
    }
