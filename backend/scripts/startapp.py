import argparse
import re
import sys
import textwrap
from pathlib import Path


def get_boilerplate(module_name: str, file_type: str) -> str:
    cap_name = module_name.capitalize()
    templates = {
        "api_init": textwrap.dedent(f"""\
            from fastapi import APIRouter
            from .{module_name}_v1 import router as {module_name}_v1_router

            {module_name}_router = APIRouter()
            {module_name}_router.include_router({module_name}_v1_router, tags=["{cap_name}"])
        """),
        "api_v1": textwrap.dedent("""\
            from fastapi import APIRouter, Depends
            from sqlalchemy.ext.asyncio import AsyncSession
            from app.database.session import get_db_session
            from app.utils.response import StandardResponse, success_response

            router = APIRouter()
        """),
        "models": textwrap.dedent(f"""\
            from sqlalchemy import Column, String
            from app.database.base_model import AuditBase

            # class {cap_name}(AuditBase):
            #     __tablename__ = "{module_name}s"
            #     name = Column(String(100), nullable=False)
        """),
        "repository": textwrap.dedent(f"""\
            # from app.database.base_repository import BaseRepository
            # from app.modules.{module_name}.models import {cap_name}

            # class {cap_name}Repository(BaseRepository[{cap_name}, None, None]):
            #     pass

            # {module_name}_repo = {cap_name}Repository({cap_name})
        """),
        "schemas": textwrap.dedent("""\
            from pydantic import BaseModel

            # class BaseSchema(BaseModel):
            #     pass
        """),
        "integration": textwrap.dedent("""\
            \"\"\"
            PUBLIC API FOR THE DOMAIN.
            Other modules are ONLY allowed to import from this file.
            \"\"\"
        """),
    }
    return templates.get(file_type, "")


def main():
    parser = argparse.ArgumentParser(description="Generate a new Domain Module.")
    parser.add_argument("module_name", type=str, help="Lowercase module name")
    args = parser.parse_args()

    module_name = args.module_name.strip().lower()
    if not re.match(r"^[a-z0-9_]+$", module_name):
        print("Error: Invalid module name.")
        sys.exit(1)

    base_dir = Path(__file__).resolve().parent.parent
    target_dir = base_dir / "src" / "app" / "modules" / module_name

    if target_dir.exists():
        print(f"Error: Module '{module_name}' already exists.")
        sys.exit(1)

    structure = {
        "api": {
            "__init__.py": get_boilerplate(module_name, "api_init"),
            f"{module_name}_v1.py": get_boilerplate(module_name, "api_v1"),
        },
        "services": {
            "__init__.py": "",
        },
        "__init__.py": "",
        "integration.py": get_boilerplate(module_name, "integration"),
        "models.py": get_boilerplate(module_name, "models"),
        "repository.py": get_boilerplate(module_name, "repository"),
        "schemas.py": get_boilerplate(module_name, "schemas"),
    }

    def create_structure(base_path: Path, node: dict):
        base_path.mkdir(parents=True, exist_ok=True)
        for name, content in node.items():
            path = base_path / name
            if isinstance(content, dict):
                create_structure(path, content)
            else:
                path.write_text(content, encoding="utf-8")

    create_structure(target_dir, structure)
    print(f"✅ Successfully created lean module: '{module_name}'")
    print("Don't forget to register it in 'api/v1.py', 'all_models.py', and 'pyproject.toml' (import-linter)!")


if __name__ == "__main__":
    main()
