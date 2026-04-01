from app.domain.entities.product import Product
from app.infrastructure.product_repository import ProductRepository
from app.presentation.schema.product_schema import CreateProductRequest


class CreateProductUseCase:
    def __init__(self) -> None:
        self.product_repository = ProductRepository()

    def execute(self, data: CreateProductRequest) -> Product:
        new_product = Product(
            name=data.name,
            description=data.description,
            price=data.price,
            stock=data.stock,
        )

        product = self.product_repository.create(new_product)

        return product
