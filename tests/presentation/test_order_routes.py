import pytest
from fastapi.testclient import TestClient

from app.infrastructure import client_repository, order_repository, product_repository
from app.infrastructure.database import clients_db, orders_db, products_db


def _valid_client_payload() -> dict[str, str | float | int]:
    return {
        "name": "João Silva",
        "email": "email@test.com",
        "tax_number": "123ABC123456",
    }


def _valid_order_payload(
    client_id: int, product_id: int
) -> dict[str, str | float | int]:
    return {
        "client_id": client_id,
        "items": [{"product_id": product_id, "quantity": 2, "unit_price": 3000.0}],
    }


@pytest.fixture(autouse=True)
def reset_order_state() -> None:
    orders_db.clear()
    order_repository._id_counter = 0


@pytest.fixture(autouse=True)
def reset_client_state() -> None:
    clients_db.clear()
    client_repository._id_counter = 0


@pytest.fixture(autouse=True)
def reset_product_state() -> None:
    products_db.clear()
    product_repository._id_counter = 0


def _create_client(api_client: TestClient) -> int:
    response = api_client.post("/v1/clients/", json=_valid_client_payload())

    assert response.status_code == 201
    return response.json()["id"]


def _create_product(api_client: TestClient) -> int:
    response = api_client.post(
        "/v1/products/",
        json={
            "name": "Notebook Pro",
            "description": "Notebook para trabalho e estudo diário.",
            "price": 4500.0,
            "stock": 10,
        },
    )

    assert response.status_code == 201
    return response.json()["id"]


def _create_order(api_client: TestClient, client_id: int, product_id: int) -> int:
    response = api_client.post(
        "/v1/orders/", json=_valid_order_payload(client_id, product_id)
    )
    assert response.status_code == 201
    return response.json()["id"]


def _create_order_with_client_and_product(api_client: TestClient) -> dict[str, int]:
    client_id = _create_client(api_client)
    product_id = _create_product(api_client)
    order_id = _create_order(api_client, client_id, product_id)

    return {"order_id": order_id, "client_id": client_id, "product_id": product_id}


def test_list_orders_returns_empty_list_when_no_orders_exist(
    api_client: TestClient,
) -> None:
    get_response = api_client.get("/v1/orders/")

    assert get_response.status_code == 200
    assert get_response.json() == []


def test_create_order_returns_201_and_created_order(
    api_client: TestClient,
) -> None:
    client_id = _create_client(api_client)
    product_id = _create_product(api_client)

    response = api_client.post(
        "/v1/orders/", json=_valid_order_payload(client_id, product_id)
    )

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "client_id": client_id,
        "items": [{"product_id": product_id, "quantity": 2, "unit_price": 3000.0}],
        "total_price": 6000.0,
        "is_canceled": False,
    }


def test_get_order_returns_404_when_order_does_not_exist(
    api_client: TestClient,
) -> None:
    response = api_client.get("/v1/orders/999")

    assert response.status_code == 404
    assert response.json() == {
        "error": "order_not_found",
        "message": "Ordem não encontrada.",
        "status_code": 404,
    }


def test_get_order_returns_200_when_order_exists(api_client: TestClient) -> None:

    data = _create_order_with_client_and_product(api_client)
    order_id = data["order_id"]
    client_id = data["client_id"]
    product_id = data["product_id"]

    response = api_client.get(f"/v1/orders/{order_id}")

    assert response.status_code == 200
    assert response.json() == {
        "id": order_id,
        "client_id": client_id,
        "items": [{"product_id": product_id, "quantity": 2, "unit_price": 3000.0}],
        "total_price": 6000.0,
        "is_canceled": False,
    }


def test_cancel_order_returns_404_when_order_does_not_exist(
    api_client: TestClient,
) -> None:
    response = api_client.patch("/v1/orders/999/cancel")

    assert response.status_code == 404
    assert response.json() == {
        "error": "order_not_found",
        "message": "Ordem não encontrada.",
        "status_code": 404,
    }


def test_cancel_order_returns_200_when_order_exists_and_is_active(
    api_client: TestClient,
) -> None:
    data = _create_order_with_client_and_product(api_client)
    order_id = data["order_id"]
    client_id = data["client_id"]
    product_id = data["product_id"]

    response = api_client.patch(f"/v1/orders/{order_id}/cancel")

    assert response.status_code == 200
    assert response.json() == {
        "id": order_id,
        "client_id": client_id,
        "items": [{"product_id": product_id, "quantity": 2, "unit_price": 3000.0}],
        "total_price": 6000.0,
        "is_canceled": True,
    }


def test_cancel_order_returns_409_when_order_is_already_canceled(
    api_client: TestClient,
) -> None:
    data = _create_order_with_client_and_product(api_client)
    order_id = data["order_id"]
    client_id = data["client_id"]
    product_id = data["product_id"]

    response = api_client.patch(f"/v1/orders/{order_id}/cancel")

    assert response.status_code == 200
    assert response.json() == {
        "id": order_id,
        "client_id": client_id,
        "items": [{"product_id": product_id, "quantity": 2, "unit_price": 3000.0}],
        "total_price": 6000.0,
        "is_canceled": True,
    }

    response = api_client.patch(f"/v1/orders/{order_id}/cancel")

    assert response.status_code == 409
    assert response.json() == {
        "error": "order_already_canceled",
        "message": "Ordem já se encontra cancelada.",
        "status_code": 409,
    }
