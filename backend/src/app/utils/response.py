from typing import Any, Dict, Generic, Optional, TypeVar

from pydantic import BaseModel

DataT = TypeVar("DataT")


class StandardResponse(BaseModel, Generic[DataT]):
    success: bool = True
    message: str = "Operation completed successfully"
    data: Optional[DataT] = None
    meta: Optional[Dict[str, Any]] = None


def success_response(data: Any = None, message: str = "Success", meta: Optional[Dict[str, Any]] = None) -> dict:
    response = {"success": True, "message": message, "data": data}
    if meta is not None:
        response["meta"] = meta
    return response
