# Base Exception
class AppError(Exception):
    def __init__(self, message: str, status_code: int, error_code: str) -> None:
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        super().__init__(message)


# HTTP-oriented categories
class NotFoundError(AppError):
    def __init__(self, message: str, error_code: str) -> None:
        super().__init__(
            message=message,
            status_code=404,
            error_code=error_code,
        )


class ConflictError(AppError):
    def __init__(self, message: str, error_code: str) -> None:
        super().__init__(
            message=message,
            status_code=409,
            error_code=error_code,
        )


class ValidationError(AppError):
    def __init__(self, message: str, error_code: str) -> None:
        super().__init__(
            message=message,
            status_code=400,
            error_code=error_code,
        )


# Cart Exceptions
class CartNotFoundError(NotFoundError):
    def __init__(self) -> None:
        super().__init__(
            message="Carrinho não encontrado.",
            error_code="cart_not_found",
        )


class CartItemNotFoundError(NotFoundError):
    def __init__(self) -> None:
        super().__init__(
            message="Produto não encontrado no carrinho.",
            error_code="cart_item_not_found",
        )


class CartItemAlreadyExistsError(ConflictError):
    def __init__(self) -> None:
        super().__init__(
            message="Produto já adicionado ao carrinho.",
            error_code="cart_item_already_exists",
        )


class CartItemAdjustError(ValidationError):
    def __init__(self) -> None:
        super().__init__(
            message="Ajuste inválido na quantidade do item do carrinho.",
            error_code="cart_item_adjust_invalid",
        )


# Order
class OrderNotFoundError(NotFoundError):
    def __init__(self) -> None:
        super().__init__(
            message="Ordem não encontrada.",
            error_code="order_not_found",
        )


class OrderAlreadyCanceledError(ConflictError):
    def __init__(self) -> None:
        super().__init__(
            message="Ordem já se encontra cancelada.",
            error_code="order_already_canceled",
        )


# Client
class ClientNotFoundError(NotFoundError):
    def __init__(self) -> None:
        super().__init__(
            message="Cliente não encontrado.",
            error_code="client_not_found",
        )


# Product
class ProductNotFoundError(NotFoundError):
    def __init__(self) -> None:
        super().__init__(
            message="Produto não encontrado.",
            error_code="product_not_found",
        )


class ProductAdjustError(ValidationError):
    def __init__(self) -> None:
        super().__init__(
            message="Ajuste inválido na quantidade do produto.",
            error_code="product_adjust_invalid",
        )


class ProductWithInvalidQuantityError(ValidationError):
    def __init__(self) -> None:
        super().__init__(
            message="Produto com quantidade inválida.",
            error_code="product_with_invalid_quantity",
        )


class ProductOutOfStockError(ValidationError):
    def __init__(self) -> None:
        super().__init__(
            message="Produto sem estoque suficiente.",
            error_code="product_out_of_stock",
        )
