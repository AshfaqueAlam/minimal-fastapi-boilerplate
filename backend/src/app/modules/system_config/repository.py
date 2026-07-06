from typing import Optional

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.base_repository import BaseRepository
from app.modules.system_config.models import SystemConfig
from app.modules.system_config.schemas import SystemConfigCreate


class SystemConfigRepository(BaseRepository[SystemConfig, SystemConfigCreate, BaseModel]):
    async def get_by_key(self, session: AsyncSession, key: str) -> Optional[SystemConfig]:
        stmt = select(SystemConfig).where(SystemConfig.key == key, SystemConfig.is_deleted.is_(False))
        result = await session.execute(stmt)
        return result.scalar_one_or_none()


system_config_repo = SystemConfigRepository(SystemConfig, search_columns=["key"])
