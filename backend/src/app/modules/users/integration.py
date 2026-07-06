"""
PUBLIC API FOR THE USERS DOMAIN.
Other modules are ONLY allowed to import from this file.
"""

from .dependencies import get_current_user
from .models import User

__all__ = ["User", "get_current_user"]
