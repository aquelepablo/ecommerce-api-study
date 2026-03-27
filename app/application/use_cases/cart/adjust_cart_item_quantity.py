from app.domain.entities.cart import Cart
from app.infrastructure.cart_repository import CartRepository


class AdjustCartItemQuantity:
    def __init__(self) -> None:
        self.cart_repository = CartRepository()

    def execute(self, client_id: int, product_id: int, quantity_variation: int) -> Cart:
        return self.cart_repository.adjust_item_quantity(
            client_id, product_id, quantity_variation
        )
