from app.domain.entities.order import Order
from app.domain.exceptions import OrderAlreadyCanceledError, OrderNotFoundError
from app.infrastructure.database import orders_db

_id_counter: int = 0


class OrderRepository:
    def create(self, order: Order) -> Order:
        global _id_counter
        _id_counter += 1

        order.id = _id_counter

        orders_db.append(order)
        return order

    def list_all(self) -> list[Order]:
        return orders_db

    def get_by_id(self, order_id: int) -> Order:
        for order in orders_db:
            if order.id == order_id:
                return order

        raise OrderNotFoundError()

    def cancel(self, order_id: int) -> Order:
        for order in orders_db:
            if order.id == order_id:
                if not order.is_canceled:
                    order.is_canceled = True
                    return order
                else:
                    raise OrderAlreadyCanceledError()

        raise OrderNotFoundError()
