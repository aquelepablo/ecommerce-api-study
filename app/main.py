from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.domain.exceptions import AppError
from app.presentation.routes import (
    cart_router,
    client_router,
    order_router,
    product_router,
)

app = FastAPI(
    title="Demo eCommerce API",
    description="API de demonstração para um e-commerce",
    version="1.0.0",
)

app.include_router(client_router.router)
app.include_router(order_router.router)
app.include_router(product_router.router)
app.include_router(cart_router.router)


@app.exception_handler(AppError)
def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.error_code,
            "message": exc.message,
            "status_code": exc.status_code,
        },
    )
