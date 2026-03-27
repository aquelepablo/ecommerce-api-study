from app.domain.entities.cart import Cart
from app.domain.entities.cart_item import CartItem
from app.infrastructure.cart_repository import CartRepository
from app.presentation.schema.cart_schema import AddCartItemRequest


class AddProductToCart:
    def __init__(self) -> None:
        self.cart_repository = CartRepository()

    def execute(self, client_id: int, data: AddCartItemRequest) -> Cart:
        new_item = CartItem(
            product_id=data.product_id,
            quantity=data.quantity,
            unit_price=data.unit_price,
        )

        cart = self.cart_repository.add_item(client_id, new_item)

        return cart
