from app.infrastructure.order_repository import OrderRepository


class ListOrderUseCase:
    def __init__(self) -> None:
        self.order_repository = OrderRepository()

    def execute(self) -> None:
        return self.order_repository.list_all()
