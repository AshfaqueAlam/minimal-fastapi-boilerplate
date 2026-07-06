from fastapi import APIRouter

from app.modules.system_config.api.media_v1 import router as media_router
from app.modules.users.api.auth_v1 import router as auth_router

api_v1_router = APIRouter(prefix="/api/v1")
api_v1_router.include_router(auth_router, prefix="/auth", tags=["Auth"])
api_v1_router.include_router(media_router, prefix="/media", tags=["System - Media"])
