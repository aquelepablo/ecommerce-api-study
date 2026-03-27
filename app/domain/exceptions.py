class CartNotFoundError(Exception):
    def __init__(self, message: str = "Carrinho não encontrado") -> None:
        super().__init__(message)


class CartItemAlreadyExistsError(Exception):
    def __init__(self, message: str = "Produto já existe no carrinho") -> None:
        super().__init__(message)


class CartItemNotFoundError(Exception):
    def __init__(self, message: str = "Produto não encontrado") -> None:
        super().__init__(message)


class CartItemAdjustError(Exception):
    def __init__(
        self, message: str = "Variação de quantidade do produto inválida."
    ) -> None:
        super().__init__(message)


class OrderNotFoundError(Exception):
    def __init__(self, message: str = "Ordem não encontrada.") -> None:
        super().__init__(message)


class OrderAlreadyCanceledError(Exception):
    def __init__(self, message: str = "Ordem já se encontra cancelada.") -> None:
        super().__init__(message)


class ClientNotFoundError(Exception):
    def __init__(self, message: str = "Cliente não encontrado.") -> None:
        super().__init__(message)


class ProductNotFoundError(Exception):
    def __init__(self, message: str = "Produto não encontrado.") -> None:
        super().__init__(message)
