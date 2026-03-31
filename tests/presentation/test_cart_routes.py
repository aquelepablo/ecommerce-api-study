import pytest
from fastapi.testclient import TestClient

from app.infrastructure import cart_repository, client_repository, product_repository
from app.infrastructure.database import carts_db, clients_db, products_db


def _valid_client_payload() -> dict[str, str | float | int]:
    return {
        "name": "João Silva",
        "email": "email@test.com",
        "tax_number": "123ABC123456",
    }


def _valid_cart_item_payload(product_id: int) -> dict[str, str | float | int]:
    return {"product_id": product_id, "quantity": 2, "unit_price": 3000.0}


@pytest.fixture(autouse=True)
def reset_cart_client_and_product_state() -> None:
    carts_db.clear()
    cart_repository._id_counter = 0

    products_db.clear()
    product_repository._id_counter = 0

    clients_db.clear()
    client_repository._id_counter = 0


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


def test_list_cart_products_returns_404_when_cart_does_not_exist(
    api_client: TestClient,
) -> None:
    client_id = 999
    response = api_client.get(f"/v1/cart/{client_id}")

    assert response.status_code == 404
    assert response.json() == {
        "error": "cart_not_found",
        "message": "Carrinho não encontrado.",
        "status_code": 404,
    }


def test_list_cart_products_returns_200_when_cart_exists(
    api_client: TestClient,
) -> None:
    client_id = _create_client(api_client)

    response = api_client.get(f"/v1/cart/{client_id}")

    assert response.status_code == 200
    assert response.json() == {
        "client_id": client_id,
        "id": 1,
        "items": [],
        "total_price": 0.0,
    }


def test_add_product_to_cart_returns_404_when_cart_does_not_exist(
    api_client: TestClient,
) -> None:
    client_id = 999
    product_id = _create_product(api_client)
    response = api_client.post(
        f"/v1/cart/{client_id}/items/", json=_valid_cart_item_payload(product_id)
    )

    assert response.status_code == 404
    assert response.json() == {
        "error": "cart_not_found",
        "message": "Carrinho não encontrado.",
        "status_code": 404,
    }


def test_add_product_to_cart_returns_200_when_product_is_added(
    api_client: TestClient,
) -> None:
    client_id = _create_client(api_client)
    product_id = _create_product(api_client)

    response = api_client.post(
        f"/v1/cart/{client_id}/items/", json=_valid_cart_item_payload(product_id)
    )

    assert response.status_code == 200
    assert response.json() == {
        "client_id": client_id,
        "id": 1,
        "items": [{"product_id": product_id, "quantity": 2, "unit_price": 3000.0}],
        "total_price": 6000.0,
    }


def test_add_product_to_cart_returns_409_when_product_is_already_in_cart(
    api_client: TestClient,
) -> None:
    client_id = _create_client(api_client)
    product_id = _create_product(api_client)

    response = api_client.post(
        f"/v1/cart/{client_id}/items/", json=_valid_cart_item_payload(product_id)
    )

    assert response.status_code == 200

    response = api_client.post(
        f"/v1/cart/{client_id}/items/", json=_valid_cart_item_payload(product_id)
    )

    assert response.status_code == 409
    assert response.json() == {
        "error": "cart_item_already_exists",
        "message": "Produto já adicionado ao carrinho.",
        "status_code": 409,
    }


def test_remove_product_from_cart_returns_404_when_cart_does_not_exist(
    api_client: TestClient,
) -> None:
    client_id = 999
    product_id = 999
    response = api_client.delete(f"/v1/cart/{client_id}/items/{product_id}")

    assert response.status_code == 404
    assert response.json() == {
        "error": "cart_not_found",
        "message": "Carrinho não encontrado.",
        "status_code": 404,
    }


def test_remove_product_from_cart_returns_404_when_product_is_not_in_cart(
    api_client: TestClient,
) -> None:
    client_id = _create_client(api_client)
    product_id = 999
    response = api_client.delete(f"/v1/cart/{client_id}/items/{product_id}")

    assert response.status_code == 404
    assert response.json() == {
        "error": "cart_item_not_found",
        "message": "Produto não encontrado no carrinho.",
        "status_code": 404,
    }


def test_remove_product_from_cart_returns_200_when_product_is_removed(
    api_client: TestClient,
) -> None:
    client_id = _create_client(api_client)
    product_id = _create_product(api_client)

    add_response = api_client.post(
        f"/v1/cart/{client_id}/items/", json=_valid_cart_item_payload(product_id)
    )

    assert add_response.status_code == 200

    response = api_client.delete(f"/v1/cart/{client_id}/items/{product_id}")

    assert response.status_code == 200
    assert response.json() == {
        "client_id": client_id,
        "id": 1,
        "items": [],
        "total_price": 0.0,
    }


def test_adjust_product_quantity_returns_404_when_cart_does_not_exist(
    api_client: TestClient,
) -> None:
    client_id = 999
    product_id = 999
    response = api_client.patch(
        f"/v1/cart/{client_id}/items/{product_id}",
        json={"quantity_variation": 1},
    )

    assert response.status_code == 404
    assert response.json() == {
        "error": "cart_not_found",
        "message": "Carrinho não encontrado.",
        "status_code": 404,
    }


def test_adjust_product_quantity_returns_404_when_product_is_not_in_cart(
    api_client: TestClient,
) -> None:
    client_id = _create_client(api_client)
    product_id = 999
    response = api_client.patch(
        f"/v1/cart/{client_id}/items/{product_id}",
        json={"quantity_variation": 1},
    )

    assert response.status_code == 404
    assert response.json() == {
        "error": "cart_item_not_found",
        "message": "Produto não encontrado no carrinho.",
        "status_code": 404,
    }


def test_adjust_product_quantity_returns_400_when_adjustment_is_invalid(
    api_client: TestClient,
) -> None:
    client_id = _create_client(api_client)
    product_id = _create_product(api_client)

    add_response = api_client.post(
        f"/v1/cart/{client_id}/items/", json=_valid_cart_item_payload(product_id)
    )

    assert add_response.status_code == 200

    response = api_client.patch(
        f"/v1/cart/{client_id}/items/{product_id}",
        json={"quantity_variation": -3},
    )

    assert response.status_code == 400
    assert response.json() == {
        "error": "cart_item_adjust_invalid",
        "message": "Ajuste inválido na quantidade do item do carrinho.",
        "status_code": 400,
    }


def test_adjust_product_quantity_returns_200_when_adjustment_is_valid(
    api_client: TestClient,
) -> None:
    client_id = _create_client(api_client)
    product_id = _create_product(api_client)

    add_response = api_client.post(
        f"/v1/cart/{client_id}/items/", json=_valid_cart_item_payload(product_id)
    )

    assert add_response.status_code == 200

    response = api_client.patch(
        f"/v1/cart/{client_id}/items/{product_id}",
        json={"quantity_variation": -1},
    )

    assert response.status_code == 200
    assert response.json() == {
        "client_id": client_id,
        "id": 1,
        "items": [{"product_id": product_id, "quantity": 1, "unit_price": 3000.0}],
        "total_price": 3000.0,
    }


def test_remove_product_from_cart_returns_200_when_when_adjustment_set_to_zero(
    api_client: TestClient,
) -> None:
    client_id = _create_client(api_client)
    product_id = _create_product(api_client)

    add_response = api_client.post(
        f"/v1/cart/{client_id}/items/", json=_valid_cart_item_payload(product_id)
    )

    assert add_response.status_code == 200

    response = api_client.patch(
        f"/v1/cart/{client_id}/items/{product_id}",
        json={"quantity_variation": -2},
    )

    assert response.status_code == 200
    assert response.json() == {
        "client_id": client_id,
        "id": 1,
        "items": [],
        "total_price": 0.0,
    }
