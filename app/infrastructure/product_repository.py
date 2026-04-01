from app.domain.entities.product import Product
from app.domain.exceptions import ProductAdjustError, ProductNotFoundError
from app.infrastructure.database import products_db

_id_counter: int = 0


class ProductRepository:
    def create(self, product: Product) -> Product:
        global _id_counter
        _id_counter += 1

        product.id = _id_counter

        products_db.append(product)
        return product

    def list_all(self) -> list[Product]:
        return products_db

    def get_by_id(self, product_id: int) -> Product:
        for product in products_db:
            if product.id == product_id:
                return product
        raise ProductNotFoundError()

    def update_product_quantity(
        self, product_id: int, quantity_variation: int
    ) -> Product:
        product = self.get_by_id(product_id)

        if product.stock + quantity_variation < 0:
            raise ProductAdjustError()

        else:
            product.stock += quantity_variation
            return product

    def delete(self, product_id: int) -> bool:
        for index, product in enumerate(products_db):
            if product.id == product_id:
                del products_db[index]
                return True
        raise ProductNotFoundError()

    def remove_stock_for_order(self, product_id: int, quantity: int) -> Product:
        return self.update_product_quantity(product_id, -quantity)

    def lock_product(self, product_id: int) -> None:
        product = self.get_by_id(product_id)
        product.locked = True

    def unlock_product(self, product_id: int) -> None:
        product = self.get_by_id(product_id)
        product.locked = False
