from sqlalchemy import JSON, Boolean, Column, String

from app.database.base_model import AuditBase


class SystemConfig(AuditBase):
    __tablename__ = "system_configs"
    key = Column(String(100), unique=True, nullable=False)
    value = Column(JSON, nullable=False)


class ApiKey(AuditBase):
    __tablename__ = "system_configs_api_keys"
    name = Column(String(100), nullable=False)
    prefix = Column(String(50), unique=True, index=True, nullable=False)
    hashed_secret = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
