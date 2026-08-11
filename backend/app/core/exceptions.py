from typing import Any
from http import HTTPStatus
from fastapi import Request, status
from fastapi.responses import JSONResponse
import logging

logger = logging.getLogger("smart_classroom.exceptions")


class BaseAppException(Exception):
    """Base exception class for application-level errors."""

    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        code: str = "BAD_REQUEST",
        details: Any = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code
        self.details = details


class DatabaseConnectionException(BaseAppException):
    def __init__(self, message: str = "Database connection error.", details: Any = None) -> None:
        super().__init__(
            message=message,
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            code="DATABASE_UNAVAILABLE",
            details=details,
        )


class ResourceNotFoundException(BaseAppException):
    def __init__(self, resource: str, identifier: Any) -> None:
        super().__init__(
            message=f"{resource} with identifier '{identifier}' was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            code="RESOURCE_NOT_FOUND",
        )


class UnauthorizedException(BaseAppException):
    def __init__(self, message: str = "Invalid credentials or token.") -> None:
        super().__init__(
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED,
            code="UNAUTHORIZED",
        )


class ForbiddenException(BaseAppException):
    def __init__(self, message: str = "Insufficient permissions to perform this action.") -> None:
        super().__init__(
            message=message,
            status_code=status.HTTP_403_FORBIDDEN,
            code="FORBIDDEN",
        )


async def app_exception_handler(request: Request, exc: BaseAppException) -> JSONResponse:
    logger.warning("Application Exception [%s]: %s (URL: %s)", exc.code, exc.message, request.url)
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "data": None,
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details,
            },
        },
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error("Unhandled Exception on %s: %s", request.url, str(exc), exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "data": None,
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected server error occurred.",
                "details": str(exc) if getattr(request.app.state, "debug", False) else None,
            },
        },
    )
