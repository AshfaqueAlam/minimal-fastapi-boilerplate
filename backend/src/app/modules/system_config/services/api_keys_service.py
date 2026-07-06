from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import verify_password
from app.modules.system_config.models import ApiKey


async def verify_api_key(session: AsyncSession, raw_key: str) -> ApiKey | None:
    try:
        prefix, secret = raw_key.split(".")
    except ValueError:
        return None

    stmt = select(ApiKey).where(ApiKey.prefix == prefix, ApiKey.is_active.is_(True), ApiKey.is_deleted.is_(False))
    result = await session.execute(stmt)
    api_key_obj = result.scalar_one_or_none()

    if not api_key_obj or not verify_password(secret, api_key_obj.hashed_secret):
        return None
    return api_key_obj
