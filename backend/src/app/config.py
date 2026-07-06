import os

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "Minimal FastAPI Boilerplate"
    DEBUG: bool = True
    SECRET_KEY: str = "change_me"
    DATABASE_URL: str = "sqlite+aiosqlite:///./minimal_fastapi_boilerplate.db"

    API_BASE_URL: str = "http://localhost:8000"
    FRONTEND_BASE_URL: str = "http://localhost:3000"

    BASE_DIR: str = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
    MEDIA_ROOT: str = os.path.join(BASE_DIR, "storage")
    LOG_DIR: str = os.path.join(BASE_DIR, "logs")

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)


settings = Settings()
os.makedirs(settings.MEDIA_ROOT, exist_ok=True)
os.makedirs(settings.LOG_DIR, exist_ok=True)
