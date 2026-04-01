from pydantic import BaseModel


class Product(BaseModel):
    id: int = 0
    name: str
    description: str
    price: float
    stock: int
    locked: bool = False
