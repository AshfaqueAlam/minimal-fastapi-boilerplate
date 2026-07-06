import os
import shutil
from pathlib import Path
from typing import BinaryIO

from fastapi.concurrency import run_in_threadpool

from app.config import settings


def _save_file_sync(file_obj: BinaryIO, target_path: Path):
    os.makedirs(target_path.parent, exist_ok=True)
    with open(target_path, "wb") as buffer:
        shutil.copyfileobj(file_obj, buffer)


class LocalStorageAdapter:
    async def upload(self, file_obj: BinaryIO, file_path: str) -> str:
        media_root = Path(settings.MEDIA_ROOT).resolve()
        target_path = (media_root / file_path.lstrip("/")).resolve()
        if not target_path.is_relative_to(media_root):
            raise ValueError("Security Error")
        await run_in_threadpool(_save_file_sync, file_obj, target_path)
        return file_path

    async def delete(self, file_path: str) -> bool:
        media_root = Path(settings.MEDIA_ROOT).resolve()
        target_path = (media_root / file_path.lstrip("/")).resolve()
        if target_path.is_relative_to(media_root) and os.path.exists(target_path):
            await run_in_threadpool(os.remove, target_path)
            return True
        return False

    def get_file_url(self, file_path: str) -> str:
        if not file_path:
            return ""
        return f"{settings.API_BASE_URL.rstrip('/')}/api/v1/media/{file_path.lstrip('/')}"


def get_storage_adapter() -> LocalStorageAdapter:
    """Factory to get the configured storage adapter."""
    return LocalStorageAdapter()
