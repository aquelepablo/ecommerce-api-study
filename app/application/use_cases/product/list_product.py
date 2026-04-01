from app.domain.entities.product import Product
from app.infrastructure.product_repository import ProductRepository


class ListProductsUseCase:
    def __init__(self) -> None:
        self.product_repository = ProductRepository()

    def execute(self) -> list[Product]:
        return self.product_repository.list_all()
