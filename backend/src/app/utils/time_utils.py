from datetime import datetime, timezone


def utc_now() -> datetime:
    """Always use this instead of datetime.now() to guarantee UTC timezone awareness."""
    return datetime.now(timezone.utc)
