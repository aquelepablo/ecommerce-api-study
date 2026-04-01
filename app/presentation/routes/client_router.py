from fastapi import APIRouter

from app.application.use_cases.client.create_client import CreateClientUseCase
from app.application.use_cases.client.delete_client import DeleteClientUseCase
from app.application.use_cases.client.get_client import GetClientUseCase
from app.application.use_cases.client.list_client import ListClientsUseCase
from app.domain.exceptions import ClientNotFoundError
from app.presentation.docs.error_responses import build_error_response_doc
from app.presentation.schema.client_schema import ClientResponse, CreateClientRequest

router = APIRouter(prefix="/v1/clients", tags=["Clients"])


@router.get(
    "/", response_model=list[ClientResponse], summary="Listar todos os clientes"
)
def list_clients() -> list[ClientResponse]:
    use_case = ListClientsUseCase()
    return use_case.execute()


@router.post(
    "/", response_model=ClientResponse, status_code=201, summary="Criar um novo Cliente"
)
def create_client(body: CreateClientRequest) -> ClientResponse:
    use_case = CreateClientUseCase()
    client = use_case.execute(body)
    return client


@router.get(
    "/{client_id}",
    response_model=ClientResponse,
    summary="Obter detalhes de um Cliente",
    responses=build_error_response_doc(ClientNotFoundError),
)
def get_client(client_id: int) -> ClientResponse:
    use_case = GetClientUseCase()
    client = use_case.execute(client_id)
    return client


@router.delete(
    "/{client_id}",
    status_code=204,
    summary="Remover um Cliente",
    responses=build_error_response_doc(ClientNotFoundError),
)
def delete_client(client_id: int) -> None:
    use_case = DeleteClientUseCase()
    use_case.execute(client_id)
