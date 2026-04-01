from app.domain.entities.product import Product
from app.infrastructure.product_repository import ProductRepository


class UpdateProductQuantityUseCase:
    def __init__(self) -> None:
        self.product_repository = ProductRepository()

    def execute(self, product_id: int, quantity: int) -> Product:
        return self.product_repository.update_product_quantity(product_id, quantity)
