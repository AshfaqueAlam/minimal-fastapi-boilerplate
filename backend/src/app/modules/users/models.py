from sqlalchemy import Boolean, Column, String
from sqlalchemy import Enum as SAEnum

from app.constants import UserRole
from app.database.base_model import AuditBase


class User(AuditBase):
    __tablename__ = "users"
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    profile_pic_path = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    role = Column(SAEnum(UserRole, name="user_role_enum"), default=UserRole.USER)
