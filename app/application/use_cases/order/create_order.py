from app.domain.entities.client import Client
from app.domain.entities.order import Order
from app.domain.entities.order_item import OrderItem
from app.domain.entities.product import Product
from app.domain.exceptions import (
    ProductOutOfStockError,
    ProductWithInvalidQuantityError,
)
from app.infrastructure.client_repository import ClientRepository
from app.infrastructure.order_repository import OrderRepository
from app.infrastructure.product_repository import ProductRepository
from app.presentation.schema.order_schema import (
    CreateOrderItemRequest,
    CreateOrderRequest,
)


class CreateOrderUseCase:
    def __init__(self) -> None:
        self.order_repository = OrderRepository()
        self.client_repository = ClientRepository()
        self.product_repository = ProductRepository()

    def execute(self, data: CreateOrderRequest) -> Order:

        products: dict[int, Product] = {}

        try:
            # Get client
            client = self.get_client_when_valid(data.client_id)

            # Get products
            products = self.get_products_when_valid(data.items)
            # validate
            self.validate_items(data.items, products)

            # Lock Products for order creation
            self.lock_product_state_for_order_creation(products)

            # Order Items
            order_items = self.create_order_items(data.items, products)

            # Order
            new_order = self.create_order(client.id, order_items)

            order = self.order_repository.create(new_order)

            return order

        finally:
            # UnLock Products after order creation
            if products:
                self.unlock_product_state_after_order_creation(products)

    def get_client_when_valid(self, client_id: int) -> Client:
        client = self.client_repository.get_by_id(client_id)
        return client

    def get_products_when_valid(
        self, items: list[CreateOrderItemRequest]
    ) -> dict[int, Product]:

        selected_products = {}

        for item in items:
            product = self.product_repository.get_by_id(item.product_id)
            selected_products[product.id] = product

        return selected_products

    def validate_items(
        self, items: list[CreateOrderItemRequest], products: dict[int, Product]
    ) -> None:

        # Validate stock
        for item in items:
            if item.quantity <= 0:
                raise ProductWithInvalidQuantityError()

            elif item.quantity > products[item.product_id].stock:
                raise ProductOutOfStockError()

            if products[item.product_id].locked:
                raise ProductOutOfStockError()

    def create_order_items(
        self, items: list[CreateOrderItemRequest], products: dict[int, Product]
    ) -> list[OrderItem]:
        order_items = []

        for item in items:
            price = products[item.product_id].price
            order_item = OrderItem(
                product_id=item.product_id, quantity=item.quantity, unit_price=price
            )

            order_items.append(order_item)

        return order_items

    def create_order(self, client_id: int, items: list[OrderItem]) -> Order:

        return Order(client_id=client_id, items=items)

    def lock_product_state_for_order_creation(
        self, products: dict[int, Product]
    ) -> None:

        for product in products.values():
            self.product_repository.lock_product(product.id)

    def unlock_product_state_after_order_creation(
        self, products: dict[int, Product]
    ) -> None:

        for product in products.values():
            self.product_repository.unlock_product(product.id)
