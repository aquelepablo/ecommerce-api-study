from pydantic import BaseModel

from app.domain.entities.cart_item import CartItem


class Cart(BaseModel):
    id: int
    client_id: int
    items: list[CartItem]
    total_price: float
