from app.domain.entities.cart import Cart
from app.domain.entities.client import Client
from app.domain.entities.order import Order
from app.domain.entities.product import Product

clients_db: list[Client] = []
products_db: list[Product] = []
orders_db: list[Order] = []
carts_db: dict[int, Cart] = {}
