from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto.lab import (
    LabDetailOut,
    LabStepOut,
    LabSubmissionOut,
    LabSummaryOut,
)
from app.domain.exceptions.catalog import CatalogNotFoundError
from app.infrastructure.db.labs_models import Lab, LabStep, LabSubmission
from app.infrastructure.db.models import Module, Track


class SqlAlchemyLabRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def _module_id(self, track_slug: str, module_slug: str) -> UUID:
        module_id = await self._session.scalar(
            select(Module.id)
            .join(Track, Track.id == Module.track_id)
            .where(
                Track.slug == track_slug,
                Track.is_published.is_(True),
                Track.deleted_at.is_(None),
                Module.slug == module_slug,
                Module.is_published.is_(True),
                Module.deleted_at.is_(None),
            )
        )
        if module_id is None:
            raise CatalogNotFoundError("module", module_slug)
        return module_id

    async def list_labs(self, track_slug: str, module_slug: str) -> list[LabSummaryOut]:
        module_id = await self._module_id(track_slug, module_slug)
        rows = await self._session.execute(
            select(Lab, func.count(LabStep.id))
            .outerjoin(LabStep, LabStep.lab_id == Lab.id)
            .where(Lab.module_id == module_id)
            .group_by(Lab.id)
            .order_by(Lab.title, Lab.slug, Lab.id)
        )
        return [
            LabSummaryOut(
                id=str(lab.id),
                slug=lab.slug,
                title=lab.title,
                difficulty=lab.difficulty,
                runner_kind=lab.runner_kind,
                step_count=int(count or 0),
            )
            for lab, count in rows.all()
        ]

    async def get_lab(self, track_slug: str, module_slug: str, lab_slug: str) -> LabDetailOut:
        module_id = await self._module_id(track_slug, module_slug)
        lab = await self._session.scalar(
            select(Lab).where(Lab.module_id == module_id, Lab.slug == lab_slug)
        )
        if lab is None:
            raise CatalogNotFoundError("lab", lab_slug)
        steps = await self._session.scalars(
            select(LabStep).where(LabStep.lab_id == lab.id).order_by(LabStep.order_no, LabStep.id)
        )
        return LabDetailOut(
            id=str(lab.id),
            slug=lab.slug,
            title=lab.title,
            difficulty=lab.difficulty,
            runner_kind=lab.runner_kind,
            steps=[
                LabStepOut(
                    id=str(step.id),
                    order_no=step.order_no,
                    instruction=step.instruction,
                    checker=dict(step.checker or {}),
                )
                for step in steps
            ],
        )

    async def submit_step_check(
        self,
        user_id: UUID,
        lab_id: UUID,
        step_id: UUID,
        results: dict[str, bool],
        duration_ms: int | None,
    ) -> LabSubmissionOut:
        step = await self._session.scalar(
            select(LabStep).where(LabStep.id == step_id, LabStep.lab_id == lab_id)
        )
        if step is None:
            raise CatalogNotFoundError("lab_step", str(step_id))

        checker = step.checker or {}
        raw_tests = checker.get("tests") if isinstance(checker, dict) else None
        valid_names: set[str] = set()
        if isinstance(raw_tests, list):
            valid_names = {
                str(item["name"])
                for item in raw_tests
                if isinstance(item, dict) and isinstance(item.get("name"), str)
            }
        if valid_names:
            unknown = sorted(set(results) - valid_names)
            if unknown:
                raise CatalogNotFoundError("lab_test", unknown[0])
            passed = all(results.get(name, False) for name in valid_names)
        else:
            passed = len(results) > 0 and all(results.values())

        submission = LabSubmission(
            user_id=user_id,
            lab_id=lab_id,
            step_id=step_id,
            status="passed" if passed else "failed",
            result={"tests": results},
            duration_ms=duration_ms,
        )
        self._session.add(submission)
        await self._session.flush()
        return LabSubmissionOut(
            id=str(submission.id),
            lab_id=str(lab_id),
            step_id=str(step_id),
            status=submission.status,
            passed=passed,
            duration_ms=duration_ms,
        )
