from fastapi import APIRouter, Depends, File, UploadFile
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import SystemException
from app.core.file_manager import FileManager
from app.core.security import create_access_token, verify_password
from app.database.session import get_db_session
from app.modules.users.dependencies import get_current_user
from app.modules.users.models import User
from app.modules.users.repository import user_repo
from app.modules.users.schemas import TokenResponse, UserResponse
from app.utils.response import StandardResponse, success_response

router = APIRouter()


@router.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends(), session: AsyncSession = Depends(get_db_session)):
    user = await user_repo.get_by_email(session, form_data.username)

    if not user or not verify_password(form_data.password, user.hashed_password):
        raise SystemException("Incorrect email or password", 401)

    return TokenResponse(access_token=create_access_token(user.id), token_type="bearer")


@router.get("/me", response_model=StandardResponse[UserResponse])
async def get_me(current_user: User = Depends(get_current_user)):
    return success_response(data=UserResponse.model_validate(current_user))


@router.patch("/me/profile-picture", response_model=StandardResponse[UserResponse])
async def upload_profile_picture(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
):
    file_path = await FileManager.handle_upload(
        file=file, domain="users", model_name="profile_pictures", old_file_path=current_user.profile_pic_path
    )
    current_user.profile_pic_path = file_path
    session.add(current_user)
    await session.commit()
    await session.refresh(current_user)
    return success_response(data=UserResponse.model_validate(current_user), message="Profile picture updated")
