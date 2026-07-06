from typing import Optional

from fastapi import Query


class FilterParams:
    def __init__(
        self,
        search: Optional[str] = Query(None, description="Search across searchable fields"),
        sort: Optional[str] = Query(None, description="Field to sort by (prefix with '-' for descending)"),
    ):
        self.search = search
        self.sort = sort
