import asyncio
import secrets
import sys
from pathlib import Path

# Add src to Python path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from app.core.security import get_password_hash  # noqa: E402
from app.database.session import async_session_factory  # noqa: E402
from app.modules.system_config.models import ApiKey  # noqa: E402


async def main():
    print("--- Create Server-to-Server API Key ---")
    name = input("Enter a name for this key (e.g., 'Payment Webhook'): ").strip()

    if not name:
        print("Error: Key name is required.")
        return

    # Generate secure prefix and secret
    prefix = secrets.token_urlsafe(8)  # ~11 chars
    secret = secrets.token_urlsafe(32)  # ~43 chars
    raw_key = f"{prefix}.{secret}"

    async with async_session_factory() as session:
        api_key_obj = ApiKey(name=name, prefix=prefix, hashed_secret=get_password_hash(secret), is_active=True)
        session.add(api_key_obj)
        await session.commit()

    print(f"\nAPI Key '{name}' created successfully!")
    print("RAW KEY (Save this now! You will NEVER be able to view it again):")
    print(f"   {raw_key}\n")
    print("Pass this key in the header: 'X-API-Key'")


if __name__ == "__main__":
    asyncio.run(main())
