from typing import Protocol
from uuid import UUID

from app.application.dto.lab import LabDetailOut, LabSubmissionOut, LabSummaryOut


class LabRepository(Protocol):
    async def list_labs(self, track_slug: str, module_slug: str) -> list[LabSummaryOut]: ...

    async def get_lab(self, track_slug: str, module_slug: str, lab_slug: str) -> LabDetailOut: ...

    async def submit_step_check(
        self,
        user_id: UUID,
        lab_id: UUID,
        step_id: UUID,
        results: dict[str, bool],
        duration_ms: int | None,
    ) -> LabSubmissionOut: ...
