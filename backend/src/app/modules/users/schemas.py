from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, computed_field

from app.constants import PASSWORD_MIN_LENGTH, UserRole
from app.core.adapters.storage import get_storage_adapter


class UserBase(BaseModel):
    email: EmailStr
    first_name: Optional[str] = None
    last_name: Optional[str] = None


class UserCreate(UserBase):
    password: str = Field(..., min_length=PASSWORD_MIN_LENGTH)


class UserResponse(UserBase):
    id: int
    profile_pic_path: Optional[str] = Field(None, exclude=True)  # Hide raw path from JSON
    is_active: bool
    is_superuser: bool
    role: UserRole

    model_config = ConfigDict(from_attributes=True)

    @computed_field
    def profile_pic_url(self) -> Optional[str]:
        """Automatically converts the database path to a full URL on every API response."""
        if not self.profile_pic_path:
            return None
        adapter = get_storage_adapter()
        return adapter.get_file_url(self.profile_pic_path)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
