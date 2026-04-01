import pytest
from fastapi.testclient import TestClient

from app.infrastructure import product_repository
from app.infrastructure.database import products_db


@pytest.fixture(autouse=True)
def reset_product_state() -> None:
    products_db.clear()
    product_repository._id_counter = 0


def _valid_product_payload() -> dict[str, str | float | int]:
    return {
        "name": "Notebook Pro",
        "description": "Notebook para trabalho e estudo diario.",
        "price": 4500.0,
        "stock": 10,
    }


def test_list_products_returns_empty_list_when_no_products_exist(
    api_client: TestClient,
) -> None:
    response = api_client.get("/v1/products/")

    assert response.status_code == 200
    assert response.json() == []


def test_create_product_returns_201_and_created_product(
    api_client: TestClient,
) -> None:
    response = api_client.post("/v1/products/", json=_valid_product_payload())

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "name": "Notebook Pro",
        "description": "Notebook para trabalho e estudo diario.",
        "price": 4500.0,
        "stock": 10,
    }


def test_get_product_returns_404_when_product_does_not_exist(
    api_client: TestClient,
) -> None:
    response = api_client.get("/v1/products/999")

    assert response.status_code == 404
    assert response.json() == {
        "error": "product_not_found",
        "message": "Produto não encontrado.",
        "status_code": 404,
    }


def test_get_product_returns_200_when_product_exists(api_client: TestClient) -> None:
    created_response = api_client.post("/v1/products/", json=_valid_product_payload())
    product_id = created_response.json()["id"]

    response = api_client.get(f"/v1/products/{product_id}")

    assert response.status_code == 200
    assert response.json() == created_response.json()


def test_update_product_quantity_returns_404_when_product_does_not_exist(
    api_client: TestClient,
) -> None:
    response = api_client.patch("/v1/products/999?quantity=5")

    assert response.status_code == 404
    assert response.json() == {
        "error": "product_not_found",
        "message": "Produto não encontrado.",
        "status_code": 404,
    }


def test_update_product_quantity_returns_400_when_stock_would_be_negative(
    api_client: TestClient,
) -> None:
    created_response = api_client.post("/v1/products/", json=_valid_product_payload())
    product_id = created_response.json()["id"]

    response = api_client.patch(f"/v1/products/{product_id}?quantity=-11")

    assert response.status_code == 400
    assert response.json() == {
        "error": "product_adjust_invalid",
        "message": "Ajuste inválido na quantidade do produto.",
        "status_code": 400,
    }


def test_update_product_quantity_returns_200_when_adjustment_is_valid(
    api_client: TestClient,
) -> None:
    created_response = api_client.post("/v1/products/", json=_valid_product_payload())
    product_id = created_response.json()["id"]

    response = api_client.patch(f"/v1/products/{product_id}?quantity=5")

    assert response.status_code == 200
    assert response.json() == {
        "id": product_id,
        "name": "Notebook Pro",
        "description": "Notebook para trabalho e estudo diario.",
        "price": 4500.0,
        "stock": 15,
    }


def test_delete_product_returns_404_when_product_does_not_exist(
    api_client: TestClient,
) -> None:
    response = api_client.delete("/v1/products/999")

    assert response.status_code == 404
    assert response.json() == {
        "error": "product_not_found",
        "message": "Produto não encontrado.",
        "status_code": 404,
    }


def test_delete_product_returns_204_when_product_exists(api_client: TestClient) -> None:
    created_response = api_client.post("/v1/products/", json=_valid_product_payload())
    product_id = created_response.json()["id"]

    response = api_client.delete(f"/v1/products/{product_id}")

    assert response.status_code == 204
    assert response.content == b""
