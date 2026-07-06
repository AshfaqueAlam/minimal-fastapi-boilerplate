from datetime import timedelta

import jwt
from pwdlib import PasswordHash

from app.config import settings
from app.constants import ACCESS_TOKEN_EXPIRE_MINUTES
from app.utils.time_utils import utc_now

password_hash = PasswordHash.recommended()


def verify_password(plain: str, hashed: str) -> bool:
    return password_hash.verify(plain, hashed)


def get_password_hash(password: str) -> str:
    return password_hash.hash(password)


def create_access_token(subject: str | int) -> str:
    expire = utc_now() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode({"exp": expire, "sub": str(subject)}, settings.SECRET_KEY, algorithm="HS256")
