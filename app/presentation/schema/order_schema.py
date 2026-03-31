from pydantic import BaseModel, Field


class OrderItemResponse(BaseModel):
    product_id: int
    quantity: int

    model_config = {"from_attributes": True}


class OrderResponse(BaseModel):
    id: int
    client_id: int
    items: list[OrderItemResponse]
    total_price: float

    model_config = {"from_attributes": True}


class CreateOrderItemRequest(BaseModel):
    product_id: int = Field(..., description="ID do produto a ser pedido")
    quantity: int = Field(..., gt=0, description="Quantidade do produto a ser pedido")


class CreateOrderRequest(BaseModel):
    client_id: int = Field(..., description="ID do cliente que fez o pedido")
    items: list[CreateOrderItemRequest] = Field(
        ...,
        description=(
            "Lista de itens do pedido, cada item deve conter 'product_id' e 'quantity'"
        ),
    )
