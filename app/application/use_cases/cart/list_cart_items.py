from app.domain.entities.cart import Cart
from app.infrastructure.cart_repository import CartRepository


class ListCartProducts:
    def __init__(self) -> None:
        self.cart_repository = CartRepository()

    def execute(self, client_id: int) -> Cart:
        return self.cart_repository.list_items(client_id)
