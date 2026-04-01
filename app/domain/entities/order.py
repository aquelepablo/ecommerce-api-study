from pydantic import BaseModel

from app.domain.entities.order_item import OrderItem


class Order(BaseModel):
    id: int = 0
    client_id: int
    items: list[OrderItem]
    total_price: float
    is_canceled: bool = False
