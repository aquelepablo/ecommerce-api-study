from http.client import HTTPException

from fastapi import APIRouter

from app.application.use_cases.product.create_product import CreateProductUseCase
from app.application.use_cases.product.delete_product import DeleteProductUseCase
from app.application.use_cases.product.get_product import GetProductUseCase
from app.application.use_cases.product.list_product import ListProductsUseCase
from app.application.use_cases.product.update_product_quantity import (
    UpdateProductQuantityUseCase,
)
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
)
def get_product(product_id: int) -> ProductResponse:
    use_case = GetProductUseCase()
    product = use_case.execute(product_id)
    return product


@router.patch(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Alterar quantidade do produto",
)
def update_product_quantity(product_id: int, quantity: int) -> ProductResponse:
    use_case = UpdateProductQuantityUseCase()
    product = use_case.execute(product_id, quantity)
    return product


@router.delete("/{product_id}", summary="Remover um produto")
def delete_product(product_id: int) -> dict[str, str]:
    use_case = DeleteProductUseCase()
    was_deleted = use_case.execute(product_id)
    if not was_deleted:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return {"message": f"Produto {product_id} removido com sucesso"}
