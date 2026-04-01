from app.domain.entities.product import Product
from app.infrastructure.product_repository import ProductRepository


class GetProductUseCase:
    def __init__(self) -> None:
        self.product_repository = ProductRepository()

    def execute(self, product_id: int) -> Product:
        return self.product_repository.get_by_id(product_id)
