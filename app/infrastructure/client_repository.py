from app.domain.entities.client import Client
from app.domain.exceptions import ClientNotFoundError
from app.infrastructure.database import clients_db

_id_counter: int = 0


class ClientRepository:
    def create(self, client: Client) -> Client:
        global _id_counter
        _id_counter += 1

        client.id = _id_counter

        clients_db.append(client)
        return client

    def list_all(self) -> list[Client]:
        return clients_db

    def get_by_id(self, client_id: int) -> Client:
        for client in clients_db:
            if client.id == client_id:
                return client
        raise ClientNotFoundError()

    def delete(self, client_id: int) -> bool:
        for index, client in enumerate(clients_db):
            if client.id == client_id:
                del clients_db[index]
                return True
        raise ClientNotFoundError()
