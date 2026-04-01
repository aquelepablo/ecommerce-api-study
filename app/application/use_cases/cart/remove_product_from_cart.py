from app.domain.entities.cart import Cart
from app.infrastructure.cart_repository import CartRepository


class RemoveProductFromCart:
    def __init__(self) -> None:
        self.cart_repository = CartRepository()

    def execute(self, client_id: int, product_id: int) -> Cart:
        return self.cart_repository.remove_item(client_id, product_id)
