from typing import Generic, List, Optional, TypeVar

from fastapi import Query
from pydantic import BaseModel

from app.constants import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    items: List[T]
    total: int
    skip: int
    limit: int


class CursorPaginatedResponse(BaseModel, Generic[T]):
    items: List[T]
    next_cursor: Optional[str] = None
    limit: int


class PaginationParams:
    def __init__(
        self,
        skip: int = Query(0, ge=0, description="Number of records to skip"),
        limit: int = Query(DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE, description="Max number of records to return"),
    ):
        self.skip = skip
        self.limit = limit


class CursorPaginationParams:
    def __init__(
        self,
        cursor: Optional[str] = Query(None, max_length=100, description="Opaque cursor string for the next page"),
        limit: int = Query(DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE, description="Max number of records to return"),
    ):
        self.cursor = cursor
        self.limit = limit
