from app.domain.entities.client import Client
from app.infrastructure.client_repository import ClientRepository


class ListClientsUseCase:
    def __init__(self) -> None:
        self.client_repository = ClientRepository()

    def execute(self) -> list[Client]:
        return self.client_repository.list_all()
