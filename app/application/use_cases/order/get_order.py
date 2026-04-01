from app.domain.entities.order import Order
from app.infrastructure.order_repository import OrderRepository


class GetOrderUseCase:
    def __init__(self) -> None:
        self.order_repository = OrderRepository()

    def execute(self, order_id: int) -> Order:
        return self.order_repository.get_by_id(order_id)
