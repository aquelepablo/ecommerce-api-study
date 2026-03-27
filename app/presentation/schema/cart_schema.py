from pydantic import BaseModel, Field


class AddCartItemRequest(BaseModel):
    product_id: int = Field(
        ..., description="ID do produto a ser adicionado ao carrinho"
    )
    quantity: int = Field(
        ..., gt=0, description="Quantidade do produto a ser adicionada ao carrinho"
    )
    unit_price: float = Field(
        ..., gt=0, description="Preço unitário do produto a ser adicionado ao carrinho"
    )


class AdjustCartItemQuantityRequest(BaseModel):
    quantity_variation: int = Field(
        ..., description="Nova quantidade do produto no carrinho"
    )


class CartItemResponse(BaseModel):
    product_id: int
    quantity: int
    unit_price: float

    model_config = {"from_attributes": True}


class CartResponse(BaseModel):
    id: int
    client_id: int
    items: list[CartItemResponse]
    total_price: float

    model_config = {"from_attributes": True}
