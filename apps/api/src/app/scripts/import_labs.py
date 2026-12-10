"""Import laboratory definitions from content/labs/*/lab.yaml into the DB.

Each lab directory holds one lab.yaml:

    slug: git-basics
    title: Git asoslari
    module: {track: ai-basics, module: dasturlash-asoslari}
    difficulty: beginner
    runner_kind: terminal
    steps:
      - instruction: ...
        checker: {files: "...", expected_commands: [...], hints: [...]}

Re-importing updates labs in place and upserts steps by order_no, so
existing submissions keep pointing at the same step rows.
"""

import argparse
import asyncio
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import yaml  # type: ignore[import-untyped]
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.labs_models import Lab, LabStep
from app.infrastructure.db.models import Module, Track
from app.infrastructure.db.session import SessionFactory


class LabImportError(ValueError):
    pass


class _ModuleRef(BaseModel):
    model_config = ConfigDict(extra="forbid")

    track: str = Field(min_length=1)
    module: str = Field(min_length=1)


class _StepSource(BaseModel):
    model_config = ConfigDict(extra="forbid")

    instruction: str = Field(min_length=1)
    checker: dict[str, object] = Field(default_factory=dict)


class LabManifest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    slug: str = Field(min_length=1)
    title: str = Field(min_length=1)
    module: _ModuleRef
    difficulty: Literal["beginner", "intermediate", "advanced"]
    runner_kind: Literal["pyodide", "terminal"]
    steps: list[_StepSource] = Field(min_length=1)


@dataclass(frozen=True)
class LabStepImport:
    order_no: int
    instruction: str
    checker: dict[str, object]


@dataclass(frozen=True)
class LabImport:
    slug: str
    title: str
    track_slug: str
    module_slug: str
    difficulty: str
    runner_kind: str
    steps: list[LabStepImport]


def load_labs(root: Path) -> list[LabImport]:
    if root.is_symlink() or not root.is_dir():
        raise LabImportError(f"{root}: labs directory does not exist")
    labs: list[LabImport] = []
    for lab_dir in sorted(path for path in root.iterdir() if path.is_dir()):
        if lab_dir.is_symlink():
            raise LabImportError(f"{lab_dir}: symlinks are not allowed in content")
        source = lab_dir / "lab.yaml"
        if source.is_symlink() or not source.is_file():
            raise LabImportError(f"{source}: lab.yaml is required")
        try:
            manifest = LabManifest.model_validate(
                yaml.safe_load(source.read_text(encoding="utf-8"))
            )
        except (OSError, UnicodeError, ValidationError, yaml.YAMLError) as error:
            raise LabImportError(f"{source}: {error}") from error
        if manifest.slug != lab_dir.name:
            raise LabImportError(f"{source}: slug must match the lab directory")
        labs.append(
            LabImport(
                slug=manifest.slug,
                title=manifest.title,
                track_slug=manifest.module.track,
                module_slug=manifest.module.module,
                difficulty=manifest.difficulty,
                runner_kind=manifest.runner_kind,
                steps=[
                    LabStepImport(
                        order_no=index, instruction=step.instruction, checker=step.checker
                    )
                    for index, step in enumerate(manifest.steps)
                ],
            )
        )
    return labs


async def import_labs(labs: list[LabImport], session: AsyncSession) -> dict[str, int]:
    stats = {"created": 0, "updated": 0}
    for item in labs:
        module_id = await session.scalar(
            select(Module.id)
            .join(Track, Track.id == Module.track_id)
            .where(Track.slug == item.track_slug, Module.slug == item.module_slug)
        )
        if module_id is None:
            raise LabImportError(
                f"lab {item.slug!r}: module {item.track_slug}/{item.module_slug} not found"
            )
        lab = await session.scalar(
            select(Lab).where(Lab.module_id == module_id, Lab.slug == item.slug)
        )
        if lab is None:
            lab = Lab(
                module_id=module_id,
                slug=item.slug,
                title=item.title,
                difficulty=item.difficulty,
                runner_kind=item.runner_kind,
            )
            session.add(lab)
            await session.flush()
            stats["created"] += 1
        else:
            lab.title = item.title
            lab.difficulty = item.difficulty
            lab.runner_kind = item.runner_kind
            stats["updated"] += 1

        existing = {
            step.order_no: step
            for step in (
                await session.scalars(select(LabStep).where(LabStep.lab_id == lab.id))
            ).all()
        }
        for step_data in item.steps:
            existing_step = existing.pop(step_data.order_no, None)
            if existing_step is None:
                session.add(
                    LabStep(
                        lab_id=lab.id,
                        order_no=step_data.order_no,
                        instruction=step_data.instruction,
                        checker=step_data.checker,
                    )
                )
            else:
                existing_step.instruction = step_data.instruction
                existing_step.checker = step_data.checker
        for stale in existing.values():
            await session.delete(stale)
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description="Import lab definitions into PostgreSQL.")
    parser.add_argument("--labs-dir", type=Path, default=Path("/content/labs"))
    args = parser.parse_args()
    labs = load_labs(args.labs_dir)

    async def run_import() -> dict[str, int]:
        async with SessionFactory() as session:
            stats = await import_labs(labs, session)
            await session.commit()
            return stats

    print(asyncio.run(run_import()))


if __name__ == "__main__":
    main()
