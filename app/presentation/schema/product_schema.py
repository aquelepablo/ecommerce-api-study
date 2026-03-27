from pydantic import BaseModel, Field


class CreateProductRequest(BaseModel):
    name: str = Field(..., min_length=3, max_length=100, description="Nome do produto")
    description: str = Field(
        ..., min_length=10, max_length=500, description="Descrição do produto"
    )
    price: float = Field(..., gt=0, description="Preço do produto")
    stock: int = Field(..., ge=0, description="Estoque do produto")


class ProductResponse(BaseModel):
    id: int
    name: str
    description: str
    price: float
    stock: int

    model_config = {"from_attributes": True}
