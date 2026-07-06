import asyncio
import sys
from getpass import getpass
from pathlib import Path

# Add src to Python path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from sqlalchemy import select  # noqa: E402

from app.constants import UserRole  # noqa: E402
from app.core.security import get_password_hash  # noqa: E402
from app.database.session import async_session_factory  # noqa: E402
from app.modules.users.models import User  # noqa: E402


async def main():
    print("--- Create Superuser ---")
    email = input("Email: ").strip()
    password = getpass("Password: ")
    first_name = input("First Name (optional): ").strip()
    last_name = input("Last Name (optional): ").strip()

    if not email or not password:
        print("Error: Email and Password are required.")
        return

    async with async_session_factory() as session:
        # Check if user already exists
        stmt = select(User).where(User.email == email)
        existing_user = (await session.execute(stmt)).scalar_one_or_none()

        if existing_user:
            print(f"Error: User with email {email} already exists.")
            return

        # Create the superuser
        user = User(
            email=email,
            hashed_password=get_password_hash(password),
            first_name=first_name,
            last_name=last_name,
            is_superuser=True,
            is_active=True,
            role=UserRole.SUPERUSER.value,
        )
        session.add(user)
        await session.commit()
        print(f"Superuser '{email}' created successfully!")


if __name__ == "__main__":
    asyncio.run(main())
