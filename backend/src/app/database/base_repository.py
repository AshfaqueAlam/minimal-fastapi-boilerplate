import base64
import binascii
from typing import Any, Dict, Generic, List, Optional, Tuple, Type, TypeVar, Union

from pydantic import BaseModel
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.base_model import Base
from app.utils.time_utils import utc_now

ModelType = TypeVar("ModelType", bound=Base)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class BaseRepository(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    def __init__(self, model: Type[ModelType], search_columns: Optional[List[str]] = None):
        self.model = model
        self.search_columns = search_columns or []

    def apply_filters(self, stmt, search: Optional[str] = None, sort: Optional[str] = None):
        if search and self.search_columns:
            safe_search = search.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            search_filters = [
                getattr(self.model, col).ilike(f"%{safe_search}%", escape="\\")
                for col in self.search_columns
                if hasattr(self.model, col)
            ]
            if search_filters:
                stmt = stmt.where(or_(*search_filters))

        if sort:
            is_desc = sort.startswith("-")
            field = sort.lstrip("-")
            if hasattr(self.model, field):
                column = getattr(self.model, field)
                stmt = stmt.order_by(column.desc() if is_desc else column.asc())
        return stmt

    async def get(self, session: AsyncSession, id: Any) -> Optional[ModelType]:
        stmt = select(self.model).where(self.model.id == id)

        if hasattr(self.model, "is_deleted"):
            stmt = stmt.where(self.model.is_deleted.is_(False))
        result = await session.execute(stmt)
        return result.scalar_one_or_none()

    async def create(
        self, session: AsyncSession, *, obj_in: CreateSchemaType, created_by_id: Optional[int] = None
    ) -> ModelType:
        obj_in_data = obj_in.model_dump()
        db_obj = self.model(**obj_in_data)
        if created_by_id and hasattr(db_obj, "created_by"):
            db_obj.created_by = created_by_id
        session.add(db_obj)
        await session.flush()
        await session.refresh(db_obj)
        return db_obj

    async def update(
        self,
        session: AsyncSession,
        *,
        db_obj: ModelType,
        obj_in: Union[UpdateSchemaType, Dict[str, Any]],
        updated_by_id: Optional[int] = None,
    ) -> ModelType:
        obj_data = {c.name: getattr(db_obj, c.name) for c in db_obj.__table__.columns}
        update_data = obj_in if isinstance(obj_in, dict) else obj_in.model_dump(exclude_unset=True)

        for field in obj_data:
            if field in update_data:
                setattr(db_obj, field, update_data[field])
        if updated_by_id and hasattr(db_obj, "updated_by"):
            db_obj.updated_by = updated_by_id
        if hasattr(db_obj, "updated_at"):
            db_obj.updated_at = utc_now()

        session.add(db_obj)
        await session.flush()
        await session.refresh(db_obj)
        return db_obj

    async def soft_delete(
        self, session: AsyncSession, *, id: int, deleted_by_id: Optional[int] = None
    ) -> Optional[ModelType]:
        db_obj = await self.get(session=session, id=id)
        if not db_obj:
            return None
        if hasattr(db_obj, "soft_delete"):
            db_obj.soft_delete(user_id=deleted_by_id)
        else:
            db_obj.is_deleted = True
        session.add(db_obj)
        await session.flush()
        return db_obj

    async def get_multi(
        self,
        session: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100,
        include_deleted: bool = False,
        search: Optional[str] = None,
        sort: Optional[str] = None,
    ) -> Tuple[List[ModelType], int]:
        stmt = select(self.model)
        count_stmt = select(func.count()).select_from(self.model)

        if not include_deleted and hasattr(self.model, "is_deleted"):
            stmt = stmt.where(self.model.is_deleted.is_(False))
            count_stmt = count_stmt.where(self.model.is_deleted.is_(False))

        stmt = self.apply_filters(stmt, search=search, sort=sort)
        count_stmt = self.apply_filters(count_stmt, search=search)

        total = (await session.execute(count_stmt)).scalar_one()
        items = list((await session.execute(stmt.offset(skip).limit(limit))).scalars().all())
        return items, total

    async def get_multi_cursor(
        self,
        session: AsyncSession,
        *,
        cursor: Optional[str] = None,
        limit: int = 100,
        include_deleted: bool = False,
        order_by_desc: bool = True,
    ) -> Tuple[List[ModelType], Optional[str]]:
        stmt = select(self.model)
        if not include_deleted and hasattr(self.model, "is_deleted"):
            stmt = stmt.where(self.model.is_deleted.is_(False))

        if cursor:
            try:
                padded_cursor = cursor + "=" * (-len(cursor) % 4)
                last_id = int(base64.urlsafe_b64decode(padded_cursor.encode()).decode())
                stmt = stmt.where(self.model.id < last_id if order_by_desc else self.model.id > last_id)
            except (ValueError, TypeError, binascii.Error):
                pass

        stmt = stmt.order_by(self.model.id.desc() if order_by_desc else self.model.id.asc()).limit(limit + 1)
        items = list((await session.execute(stmt)).scalars().all())

        next_cursor = None
        if len(items) > limit:
            items.pop()  # Remove the extra item used for lookahead
            last_item = items[-1]  # Get the actual last item of the current page
            next_cursor = base64.urlsafe_b64encode(str(last_item.id).encode()).decode().rstrip("=")

        return items, next_cursor
