from app.domain.entities.order import Order
from app.infrastructure.order_repository import OrderRepository


class CancelOrderUseCase:
    def __init__(self) -> None:
        self.order_repository = OrderRepository()

    def execute(self, order_id: int) -> Order:
        return self.order_repository.cancel(order_id)
