from app.domain.entities.user import User


class Client(User):
    tax_number: str
