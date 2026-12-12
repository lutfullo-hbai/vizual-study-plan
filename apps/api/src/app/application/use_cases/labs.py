from uuid import UUID

from app.application.dto.lab import LabDetailOut, LabSubmissionOut, LabSummaryOut
from app.application.ports.lab_repository import LabRepository


class ListLabs:
    def __init__(self, labs: LabRepository) -> None:
        self._labs = labs

    async def execute(self, track_slug: str, module_slug: str) -> list[LabSummaryOut]:
        return await self._labs.list_labs(track_slug, module_slug)


class GetLab:
    def __init__(self, labs: LabRepository) -> None:
        self._labs = labs

    async def execute(self, track_slug: str, module_slug: str, lab_slug: str) -> LabDetailOut:
        return await self._labs.get_lab(track_slug, module_slug, lab_slug)


class SubmitLabStepCheck:
    def __init__(self, labs: LabRepository) -> None:
        self._labs = labs

    async def execute(
        self,
        user_id: UUID,
        lab_id: UUID,
        step_id: UUID,
        results: dict[str, bool],
        duration_ms: int | None,
    ) -> LabSubmissionOut:
        return await self._labs.submit_step_check(user_id, lab_id, step_id, results, duration_ms)
