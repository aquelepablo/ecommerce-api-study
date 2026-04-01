from pydantic import BaseModel, Field


class CreateClientRequest(BaseModel):
    name: str = Field(
        ..., min_length=3, max_length=100, description="Nome completo do cliente"
    )
    email: str = Field(..., pattern=r"^\S+@\S+\.\S+$", description="Email do cliente")
    tax_number: str = Field(
        ..., min_length=11, max_length=14, description="CPF ou CNPJ do cliente"
    )


class ClientResponse(BaseModel):
    id: int
    name: str
    email: str
    tax_number: str

    model_config = {"from_attributes": True}
