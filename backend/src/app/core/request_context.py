import uuid
from contextvars import ContextVar

# Thread-safe, async-safe global context variable
request_id_ctx_var: ContextVar[str] = ContextVar("request_id", default="-")


def get_request_id() -> str:
    return request_id_ctx_var.get()


def set_request_id(request_id: str = None) -> str:
    req_id = request_id or uuid.uuid4().hex
    request_id_ctx_var.set(req_id)
    return req_id
