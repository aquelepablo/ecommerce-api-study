from fastapi import FastAPI

from app.presentation.routes import (
    cart_router,
    client_router,
    order_router,
    product_router,
)

app = FastAPI(
    title="Demo eCommerce API",
    description="API de demonstração para um ecommerce",
    version="1.0.0",
)

app.include_router(client_router.router)
app.include_router(order_router.router)
app.include_router(product_router.router)
app.include_router(cart_router.router)
