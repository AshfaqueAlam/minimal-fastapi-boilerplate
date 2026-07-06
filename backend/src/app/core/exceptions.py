from typing import Any, Dict, Optional

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.core.logger import logger
from app.core.request_context import get_request_id


class SystemException(Exception):
    def __init__(
        self,
        message: str,
        status_code: int = 500,
        error_code: str = "INTERNAL_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)


class NotFoundException(SystemException):
    def __init__(self, message: str = "Resource not found"):
        super().__init__(message, status_code=404, error_code="NOT_FOUND")


class UnauthorizedException(SystemException):
    def __init__(self, message: str = "Authentication required"):
        super().__init__(message, status_code=401, error_code="UNAUTHORIZED")


class ForbiddenException(SystemException):
    def __init__(self, message: str = "Insufficient permissions"):
        super().__init__(message, status_code=403, error_code="FORBIDDEN")


class BadRequestException(SystemException):
    def __init__(self, message: str = "Invalid request parameters", details: Optional[Dict] = None):
        super().__init__(message, status_code=400, error_code="BAD_REQUEST", details=details)


def setup_exception_handlers(app):
    @app.exception_handler(SystemException)
    async def custom_handler(request: Request, exc: SystemException):
        logger.warning(f"SystemException: {exc.error_code} - {exc.message}")
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "message": exc.message,
                "error_code": exc.error_code,
                "details": exc.details,
                "request_id": get_request_id(),
            },
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        formatted_errors = {str(err["loc"][-1]) if err.get("loc") else "unknown": err["msg"] for err in exc.errors()}
        logger.warning(f"Validation Error at {request.url.path}: {formatted_errors}")
        return JSONResponse(
            status_code=422,
            content={
                "success": False,
                "message": "Data validation failed",
                "error_code": "VALIDATION_ERROR",
                "details": formatted_errors,
                "request_id": get_request_id(),
            },
        )

    @app.exception_handler(IntegrityError)
    async def sqlalchemy_integrity_error_handler(request: Request, exc: IntegrityError):
        logger.error(f"Database Integrity Error: {str(exc.orig)}")
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": "A database constraint was violated.",
                "error_code": "DB_INTEGRITY_ERROR",
                "details": {},
                "request_id": get_request_id(),
            },
        )

    @app.exception_handler(Exception)
    async def global_catch_all_exception_handler(request: Request, exc: Exception):
        logger.exception(f"UNHANDLED-EXCEPTION at {request.url.path} ---> {str(exc)}", exc_info=exc)
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "An unexpected internal server error occurred.",
                "error_code": "SERVER_ERROR",
                "details": {},
                "request_id": get_request_id(),
            },
        )
