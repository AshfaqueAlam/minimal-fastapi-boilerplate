import asyncio
import sys
from pathlib import Path

# Setup paths to allow app imports
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from app.core.logger import logger  # noqa: E402


async def main():
    logger.info("Scratch pad running...")
    # async with async_session_factory() as session:
    #    pass


if __name__ == "__main__":
    asyncio.run(main())
