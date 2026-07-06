from enum import Enum

# import re

# Application Defaults
DEFAULT_PAGE_SIZE = 100
MAX_PAGE_SIZE = 1000

# Security & Validation
PASSWORD_MIN_LENGTH = 8
MAX_UPLOAD_SIZE_MB = 25
ALLOWED_IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp"]

# Regex Patterns
# EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")


# Roles & Permissions
class UserRole(str, Enum):
    SUPERUSER = "superuser"
    ADMIN = "admin"
    USER = "user"


# Standard Date Formats
# DATETIME_FORMAT_ISO = "%Y-%m-%dT%H:%M:%S%z"

# Security & Tokens
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# Logging
LOG_FILE_MAX_BYTES = 20 * 1024 * 1024  # 20 MB
LOG_FILE_BACKUP_COUNT = 5
