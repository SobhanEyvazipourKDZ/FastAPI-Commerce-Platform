"""Domain exceptions and the handlers that translate them into API responses."""
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError


class AppException(Exception):
    """Base class for expected, catchable application errors."""

    status_code: int = status.HTTP_400_BAD_REQUEST
    detail: str = "Application error."
    code: str = "app_error"

    def __init__(self, detail: str | None = None):
        if detail is not None:
            self.detail = detail
        super().__init__(self.detail)


class NotFoundError(AppException):
    status_code = status.HTTP_404_NOT_FOUND
    detail = "Resource not found."
    code = "not_found"


class AlreadyExistsError(AppException):
    status_code = status.HTTP_409_CONFLICT
    detail = "Resource already exists."
    code = "already_exists"


class AuthenticationError(AppException):
    status_code = status.HTTP_401_UNAUTHORIZED
    detail = "Could not validate credentials."
    code = "authentication_error"


class PermissionDeniedError(AppException):
    status_code = status.HTTP_403_FORBIDDEN
    detail = "You do not have permission to perform this action."
    code = "permission_denied"


class BusinessRuleError(AppException):
    status_code = status.HTTP_422_UNPROCESSABLE_CONTENT
    detail = "The request violates a business rule."
    code = "business_rule_violation"


class RateLimitError(AppException):
    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    detail = "Too many requests. Please slow down."
    code = "rate_limited"


class PaymentError(AppException):
    status_code = status.HTTP_402_PAYMENT_REQUIRED
    detail = "Payment could not be processed."
    code = "payment_error"


def _error_response(status_code: int, code: str, detail: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": code, "detail": detail}},
    )


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppException)
    async def _app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
        return _error_response(exc.status_code, exc.code, exc.detail)

    @app.exception_handler(RequestValidationError)
    async def _validation_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={
                "error": {
                    "code": "validation_error",
                    "detail": "Request validation failed.",
                    "fields": exc.errors(),
                }
            },
        )

    @app.exception_handler(IntegrityError)
    async def _integrity_handler(request: Request, exc: IntegrityError) -> JSONResponse:
        return _error_response(
            status.HTTP_409_CONFLICT,
            "integrity_error",
            "The operation conflicts with existing data.",
        )
