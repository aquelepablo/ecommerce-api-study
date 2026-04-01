from app.domain.entities.client import Client
from app.infrastructure.client_repository import ClientRepository


class DeleteClientUseCase:
    def __init__(self) -> None:
        self.client_repository = ClientRepository()

    def execute(self, client_id: int) -> Client:
        return self.client_repository.delete(client_id)
