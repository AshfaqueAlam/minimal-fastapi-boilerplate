from typing import Any, Dict

from pydantic import BaseModel


class SystemConfigCreate(BaseModel):
    key: str
    value: Dict[str, Any]
