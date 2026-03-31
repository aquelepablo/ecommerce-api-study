from fastapi import APIRouter

from app.application.use_cases.order.cancel_order import CancelOrderUseCase
from app.application.use_cases.order.create_order import CreateOrderUseCase
from app.application.use_cases.order.get_order import GetOrderUseCase
from app.application.use_cases.order.list_order import ListOrderUseCase
from app.domain.exceptions import OrderAlreadyCanceledError, OrderNotFoundError
from app.presentation.docs.error_responses import build_error_response_doc
from app.presentation.schema.order_schema import CreateOrderRequest, OrderResponse

router = APIRouter(prefix="/v1/orders", tags=["orders"])


@router.get("/", response_model=list[OrderResponse], summary="Listar todas as ordens")
def list_orders() -> list[OrderResponse]:
    use_case = ListOrderUseCase()
    return use_case.execute()


@router.post(
    "/", response_model=OrderResponse, status_code=201, summary="Criar uma nova Ordem"
)
def create_order(body: CreateOrderRequest) -> OrderResponse:
    use_case = CreateOrderUseCase()
    order = use_case.execute(body)
    return order


@router.get(
    "/{order_id}",
    response_model=OrderResponse,
    summary="Obter detalhes de uma Ordem",
    responses=build_error_response_doc(OrderNotFoundError),
)
def get_order_by_id(order_id: int) -> OrderResponse:
    use_case = GetOrderUseCase()
    order = use_case.execute(order_id)
    return order


@router.patch(
    "/{order_id}/cancel",
    response_model=OrderResponse,
    summary="Cancelar uma Ordem",
    responses=build_error_response_doc(
        OrderAlreadyCanceledError,
        OrderNotFoundError,
    ),
)
def cancel_order(order_id: int) -> OrderResponse:
    use_case = CancelOrderUseCase()
    order = use_case.execute(order_id)
    return order
