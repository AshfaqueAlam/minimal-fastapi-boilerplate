from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer
from sqlalchemy.orm import declarative_base, declared_attr

from app.utils.time_utils import utc_now

Base = declarative_base()


class AuditBase(Base):
    __abstract__ = True
    id = Column(Integer, primary_key=True, autoincrement=True)
    # Timestamps
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    # Flags
    is_deleted = Column(Boolean, default=False, nullable=False)

    # Audit tracking (Using declared_attr to avoid circular foreign key issues)
    @declared_attr
    def created_by(cls):
        return Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    @declared_attr
    def updated_by(cls):
        return Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    @declared_attr
    def deleted_by(cls):
        return Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    def soft_delete(self, user_id: int = None):
        """Fat model method for soft deletion."""
        self.is_deleted = True
        self.deleted_at = utc_now()
        if user_id:
            self.deleted_by = user_id
