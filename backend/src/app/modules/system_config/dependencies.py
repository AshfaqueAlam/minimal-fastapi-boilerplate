from fastapi import Depends
from fastapi.security import APIKeyHeader
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import UnauthorizedException
from app.database.session import get_db_session
from app.modules.system_config.services.api_keys_service import verify_api_key

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def get_api_key(api_key: str = Depends(api_key_header), session: AsyncSession = Depends(get_db_session)) -> str:
    if not api_key:
        raise UnauthorizedException("Missing API Key header")

    valid_key_obj = await verify_api_key(session, api_key)
    if not valid_key_obj:
        raise UnauthorizedException("Invalid or revoked API Key")
    return valid_key_obj
