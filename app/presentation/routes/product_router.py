from fastapi import APIRouter

from app.application.use_cases.product.create_product import CreateProductUseCase
from app.application.use_cases.product.delete_product import DeleteProductUseCase
from app.application.use_cases.product.get_product import GetProductUseCase
from app.application.use_cases.product.list_product import ListProductsUseCase
from app.application.use_cases.product.update_product_quantity import (
    UpdateProductQuantityUseCase,
)
from app.domain.exceptions import ProductAdjustError, ProductNotFoundError
from app.presentation.docs.error_responses import build_error_response_doc
from app.presentation.schema.product_schema import CreateProductRequest, ProductResponse

router = APIRouter(prefix="/v1/products", tags=["Products"])


@router.get(
    "/", response_model=list[ProductResponse], summary="Listar todos os produtos"
)
def list_products() -> list[ProductResponse]:
    use_case = ListProductsUseCase()
    return use_case.execute()


@router.post(
    "/",
    response_model=ProductResponse,
    status_code=201,
    summary="Criar um novo produto",
)
def create_product(body: CreateProductRequest) -> ProductResponse:
    use_case = CreateProductUseCase()
    product = use_case.execute(body)
    return product


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Obter detalhes de um produto",
    responses=build_error_response_doc(ProductNotFoundError),
)
def get_product(product_id: int) -> ProductResponse:
    use_case = GetProductUseCase()
    product = use_case.execute(product_id)
    return product


@router.patch(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Alterar quantidade do produto",
    responses=build_error_response_doc(ProductAdjustError, ProductNotFoundError),
)
def update_product_quantity(product_id: int, quantity: int) -> ProductResponse:
    use_case = UpdateProductQuantityUseCase()
    product = use_case.execute(product_id, quantity)
    return product


@router.delete(
    "/{product_id}",
    status_code=204,
    summary="Remover um produto",
    responses=build_error_response_doc(ProductNotFoundError),
)
def delete_product(product_id: int) -> None:
    use_case = DeleteProductUseCase()
    use_case.execute(product_id)
