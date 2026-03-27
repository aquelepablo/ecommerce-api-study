from app.domain.entities.order import Order
from app.infrastructure.order_repository import OrderRepository
from app.presentation.schema.order_schema import CreateOrderRequest


class CreateOrderUseCase:
    def __init__(self) -> None:
        self.order_repository = OrderRepository()

    def execute(self, data: CreateOrderRequest) -> Order:
        new_order = Order(client_id=data.client_id, items=data.items)

        order = self.order_repository.create(new_order)

        return order
