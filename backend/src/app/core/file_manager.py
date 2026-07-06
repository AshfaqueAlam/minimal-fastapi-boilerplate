import mimetypes
import os

from fastapi import UploadFile

from app.constants import ALLOWED_IMAGE_TYPES, MAX_UPLOAD_SIZE_MB
from app.core.adapters.storage import LocalStorageAdapter
from app.core.exceptions import BadRequestException
from app.utils.file_utils import generate_storage_path


class FileManager:
    @staticmethod
    async def handle_upload(
        file: UploadFile,
        domain: str,
        model_name: str,
        allowed_types: list[str] = None,
        max_size_mb: int = None,
        old_file_path: str = None,
    ) -> str:
        allowed_types = allowed_types or ALLOWED_IMAGE_TYPES
        max_size_mb = max_size_mb or MAX_UPLOAD_SIZE_MB

        # 1. Validate MIME Type & Spoofing
        ext = os.path.splitext(file.filename)[1].lower()
        expected_mime, _ = mimetypes.guess_type(f"dummy{ext}")
        if file.content_type not in allowed_types or expected_mime not in allowed_types:
            raise BadRequestException(f"Invalid file type. Allowed: {', '.join(allowed_types)}")

        # 2. Safely validate size utilizing FastAPI's native property (No pointer corruption)
        if file.size and (file.size / (1024 * 1024)) > max_size_mb:
            raise BadRequestException(f"File size exceeds limit of {max_size_mb}MB.")

        file_path = generate_storage_path(domain=domain, model_name=model_name, filename=file.filename)
        adapter = LocalStorageAdapter()
        await adapter.upload(file.file, file_path)
        if old_file_path:
            await adapter.delete(old_file_path)
        return file_path
