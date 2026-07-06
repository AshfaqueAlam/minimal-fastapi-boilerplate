import os
import uuid


def generate_storage_path(domain: str, model_name: str, filename: str) -> str:
    ext = os.path.splitext(filename)[1].lower()
    if ext in [".jpg", ".png", ".jpeg", ".webp"]:
        folder = "images"
    elif ext in [".csv", ".pdf", ".doc", ".docx", ".xlsx", ".xls"]:
        folder = "documents"
    else:
        folder = "others"
    return f"{domain}/{model_name}/{folder}/{uuid.uuid4().hex}{ext}"
