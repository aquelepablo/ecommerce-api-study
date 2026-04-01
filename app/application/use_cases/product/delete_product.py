from app.domain.entities.product import Product
from app.infrastructure.product_repository import ProductRepository


class DeleteProductUseCase:
    def __init__(self) -> None:
        self.product_repository = ProductRepository()

    def execute(self, product_id: int) -> Product:
        return self.product_repository.delete(product_id)
