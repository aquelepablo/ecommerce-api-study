from app.domain.entities.client import Client
from app.infrastructure.client_repository import ClientRepository
from app.presentation.schema.client_schema import CreateClientRequest


class CreateClientUseCase:
    def __init__(self) -> None:
        self.client_repository = ClientRepository()

    def execute(self, data: CreateClientRequest) -> Client:
        new_client = Client(
            id=0, name=data.name, email=data.email, tax_number=data.tax_number
        )

        client = self.client_repository.create(new_client)

        return client
