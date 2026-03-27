from fastapi import FastAPI

from app.presentation.routes import client_router

app = FastAPI(
    title="Demo eCommerce API",
    description="API de demonstração para um ecommerce",
    version="1.0.0",
)

app.include_router(client_router.router)
