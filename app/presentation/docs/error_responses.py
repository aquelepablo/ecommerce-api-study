from app.domain.exceptions import AppError
from app.presentation.schema.error_schema import ErrorResponse


def build_error_response_doc(*errors: type[AppError]) -> dict[int, dict]:
    responses = {}

    for error in errors:
        exc = error()
        existing = responses.get(exc.status_code)

        if existing is None:
            responses[exc.status_code] = {
                "model": ErrorResponse,
                "description": exc.message,
            }
            continue

        current_description = existing["description"]

        if exc.message not in current_description:
            existing["description"] = f"{current_description} / {exc.message}"

    return responses
