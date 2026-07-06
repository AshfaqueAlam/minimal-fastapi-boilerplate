from pathlib import Path

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse

from app.config import settings
from app.core.exceptions import NotFoundException
from app.modules.users.integration import User, get_current_user

router = APIRouter()


@router.get("/{domain}/{model_name}/{folder}/{filename}")
async def get_secure_media(
    domain: str, model_name: str, folder: str, filename: str, current_user: User = Depends(get_current_user)
):
    """Serves files securely from the local filesystem."""
    media_root = Path(settings.MEDIA_ROOT).resolve()
    file_path = (media_root / domain / model_name / folder / filename).resolve()
    if not file_path.exists() or not file_path.is_relative_to(media_root):
        raise NotFoundException("File not found.")
    return FileResponse(file_path)
