from pydantic import BaseModel, Field


class CreateOrderRequest(BaseModel):
    client_id: int = Field(..., description="ID do cliente que fez o pedido")
    items: list[dict] = Field(
        ...,
        description=(
            "Lista de itens do pedido, cada item deve conter "
            "'product_id', 'quantity' e 'unit_price'"
        ),
    )


class OrderItemResponse(BaseModel):
    product_id: int
    quantity: int
    unit_price: float

    model_config = {"from_attributes": True}


class OrderResponse(BaseModel):
    id: int
    client_id: int
    items: list[OrderItemResponse]
    total_price: float

    model_config = {"from_attributes": True}
