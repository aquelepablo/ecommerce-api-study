from app.domain.entities.cart import Cart
from app.domain.entities.cart_item import CartItem
from app.domain.exceptions import (
    CartItemAdjustError,
    CartItemAlreadyExistsError,
    CartItemNotFoundError,
    CartNotFoundError,
)
from app.infrastructure.database import carts_db

_id_counter: int = 0


class CartRepository:
    def create(self, client_id: int) -> Cart:
        global _id_counter
        _id_counter += 1

        cart = Cart(id=_id_counter, client_id=client_id, items=[], total_price=0.0)

        carts_db[client_id] = cart
        return cart

    def list_items(self, client_id: int) -> Cart:
        cart = carts_db.get(client_id)
        if cart is None:
            raise CartNotFoundError()
        return cart

    def add_item(self, client_id: int, new_item: CartItem) -> Cart:
        cart = carts_db.get(client_id)
        if cart is None:
            raise CartNotFoundError()

        for existing_item in cart.items:
            if existing_item.product_id == new_item.product_id:
                raise CartItemAlreadyExistsError()

        cart.items.append(new_item)
        cart.total_price += new_item.quantity * new_item.unit_price

        return cart

    def adjust_item_quantity(
        self, client_id: int, product_id: int, quantity_variation: int
    ) -> Cart:
        cart = carts_db.get(client_id)
        if cart is None:
            raise CartNotFoundError()

        for existing_item in cart.items:
            if existing_item.product_id == product_id:
                if existing_item.quantity + quantity_variation < 0:
                    raise CartItemAdjustError()

                elif existing_item.quantity + quantity_variation == 0:
                    return self.remove_item(client_id, product_id)

                else:
                    cart.total_price += quantity_variation * existing_item.unit_price
                    existing_item.quantity += quantity_variation
                    return cart

        raise CartItemNotFoundError()

    def remove_item(self, client_id: int, product_id: int) -> Cart:
        cart = carts_db.get(client_id)
        if cart is None:
            raise CartNotFoundError()

        for index, existing_item in enumerate(cart.items):
            if existing_item.product_id == product_id:
                cart.total_price -= existing_item.quantity * existing_item.unit_price

                del cart.items[index]
                return cart

        raise CartItemNotFoundError()
