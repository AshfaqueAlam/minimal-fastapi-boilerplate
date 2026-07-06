from typing import Optional

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.database.base_repository import BaseRepository
from app.modules.users.models import User
from app.modules.users.schemas import UserCreate
from app.utils.time_utils import utc_now


class UserRepository(BaseRepository[User, UserCreate, BaseModel]):
    async def create(self, session: AsyncSession, *, obj_in: UserCreate, created_by_id: Optional[int] = None) -> User:
        obj_in_data = obj_in.model_dump()
        password = obj_in_data.pop("password")
        obj_in_data["hashed_password"] = get_password_hash(password)

        db_obj = self.model(**obj_in_data)
        if created_by_id and hasattr(db_obj, "created_by"):
            db_obj.created_by = created_by_id
        session.add(db_obj)
        await session.flush()
        await session.refresh(db_obj)
        return db_obj

    async def get_by_email(self, session: AsyncSession, email: str) -> Optional[User]:
        stmt = select(User).where(User.email == email, User.is_deleted.is_(False))
        result = await session.execute(stmt)
        return result.scalar_one_or_none()

    async def soft_delete(
        self, session: AsyncSession, *, id: int, deleted_by_id: Optional[int] = None
    ) -> Optional[User]:
        """Override to free up the unique email address upon deletion."""
        user = await super().soft_delete(session, id=id, deleted_by_id=deleted_by_id)
        if user:
            # Append .deleted.TIMESTAMP to prevent UniqueConstraint collisions later
            timestamp = int(utc_now().timestamp())
            safe_email = user.email[:200]
            user.email = f"{safe_email}.deleted.{timestamp}"
            session.add(user)
            await session.flush()
        return user


user_repo = UserRepository(User, search_columns=["email"])
