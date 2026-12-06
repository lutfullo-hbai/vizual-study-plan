import argparse
import asyncio
import json
from pathlib import Path

from app.infrastructure.db.repositories.content_import_repository import (
    SqlAlchemyContentImportRepository,
)
from app.infrastructure.db.uow import unit_of_work
from app.scripts.content_source import load_content


async def _import_content(root: Path) -> dict[str, int]:
    bundles = load_content(root)
    async with unit_of_work() as uow:
        return await SqlAlchemyContentImportRepository(uow.session).import_lessons(bundles)


def main() -> None:
    parser = argparse.ArgumentParser(description="Import catalog content into PostgreSQL.")
    parser.add_argument("--content-dir", type=Path, default=Path("/content"))
    args = parser.parse_args()
    print(json.dumps(asyncio.run(_import_content(args.content_dir)), sort_keys=True))


if __name__ == "__main__":
    main()
