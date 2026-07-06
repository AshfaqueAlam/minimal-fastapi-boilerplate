import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.core.logger import logger
from app.core.request_context import request_id_ctx_var


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    """Extracts or generates a unique Request ID for tracing."""

    async def dispatch(self, request: Request, call_next) -> Response:
        request_id = request.headers.get("X-Request-ID", uuid.uuid4().hex)
        req_token = request_id_ctx_var.set(request_id)
        try:
            response = await call_next(request)
            response.headers["X-Request-ID"] = request_id
            return response
        finally:
            request_id_ctx_var.reset(req_token)


class RequestLoggerMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.perf_counter()
        try:
            response = await call_next(request)
            status_code = response.status_code
        except Exception as e:
            status_code = 500
            raise e
        finally:
            process_time_ms = (time.perf_counter() - start_time) * 1000
            # Mute health check spam in the logs
            if not request.url.path.startswith("/health"):
                logger.info(
                    f"{request.method} {request.url.path} | Status: {status_code} | Duration: {process_time_ms:.2f}ms"
                )

        if "response" in locals():
            response.headers["X-Process-Time"] = str(process_time_ms / 1000)
            return response
