from fastapi import APIRouter

from app.application.use_cases.cart.add_product_to_cart import AddProductToCart
from app.application.use_cases.cart.adjust_cart_item_quantity import (
    AdjustCartItemQuantity,
)
from app.application.use_cases.cart.list_cart_items import ListCartProducts
from app.application.use_cases.cart.remove_product_from_cart import (
    RemoveProductFromCart,
)
from app.domain.exceptions import (
    CartItemAdjustError,
    CartItemAlreadyExistsError,
    CartItemNotFoundError,
    CartNotFoundError,
)
from app.presentation.docs.error_responses import build_error_response_doc
from app.presentation.schema.cart_schema import (
    AddCartItemRequest,
    AdjustCartItemQuantityRequest,
    CartResponse,
)

router = APIRouter(prefix="/v1/cart", tags=["Cart"])


@router.get(
    "/{client_id}",
    response_model=CartResponse,
    summary="Listar produtos dos carrinho",
    responses=build_error_response_doc(CartNotFoundError),
)
def list_cart_products(client_id: int) -> CartResponse:
    use_case = ListCartProducts()
    cart = use_case.execute(client_id)
    return cart


@router.post(
    "/{client_id}/items/",
    response_model=CartResponse,
    summary="Adicionar produto no carrinho",
    responses=build_error_response_doc(
        CartItemAlreadyExistsError,
        CartNotFoundError,
    ),
)
def add_product_to_cart(client_id: int, cart_item: AddCartItemRequest) -> CartResponse:
    use_case = AddProductToCart()
    cart = use_case.execute(client_id, cart_item)
    return cart


@router.delete(
    "/{client_id}/items/{product_id}",
    response_model=CartResponse,
    summary="Remover produto do carrinho",
    responses=build_error_response_doc(CartItemNotFoundError, CartNotFoundError),
)
def remove_product_from_cart(client_id: int, product_id: int) -> CartResponse:
    use_case = RemoveProductFromCart()
    cart = use_case.execute(client_id, product_id)
    return cart


@router.patch(
    "/{client_id}/items/{product_id}",
    response_model=CartResponse,
    summary="Alterar quantidade do produto no carrinho",
    responses=build_error_response_doc(
        CartItemAdjustError,
        CartItemNotFoundError,
        CartNotFoundError,
    ),
)
def adjust_product_quantity_on_cart(
    client_id: int, product_id: int, item_updated: AdjustCartItemQuantityRequest
) -> CartResponse:
    use_case = AdjustCartItemQuantity()
    cart = use_case.execute(client_id, product_id, item_updated.quantity_variation)
    return cart
