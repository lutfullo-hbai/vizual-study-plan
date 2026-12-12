from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.use_cases.labs import GetLab, ListLabs, SubmitLabStepCheck
from app.domain.exceptions.auth import InvalidAccessTokenError
from app.infrastructure.db.repositories.lab_repository import SqlAlchemyLabRepository
from app.infrastructure.db.session import get_db_session
from app.interfaces.http.dependencies import UserProfileUseCases, get_user_profile_use_cases
from app.interfaces.http.schemas.lab import (
    LabDetailOut,
    LabStepCheckRequest,
    LabSubmissionOut,
    LabSummaryOut,
)

router = APIRouter(prefix="/api/v1", tags=["labs"])
DbSession = Annotated[AsyncSession, Depends(get_db_session)]
bearer_scheme = HTTPBearer(auto_error=False)
BearerCredentials = Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)]
ProfileCases = Annotated[UserProfileUseCases, Depends(get_user_profile_use_cases)]


@router.get(
    "/tracks/{track_slug}/modules/{module_slug}/labs",
    response_model=list[LabSummaryOut],
)
async def list_labs(
    track_slug: str,
    module_slug: str,
    session: DbSession,
) -> list[LabSummaryOut]:
    labs = await ListLabs(SqlAlchemyLabRepository(session)).execute(track_slug, module_slug)
    return [LabSummaryOut.model_validate(lab, from_attributes=True) for lab in labs]


@router.get(
    "/tracks/{track_slug}/modules/{module_slug}/labs/{lab_slug}",
    response_model=LabDetailOut,
)
async def get_lab(
    track_slug: str,
    module_slug: str,
    lab_slug: str,
    session: DbSession,
) -> LabDetailOut:
    lab = await GetLab(SqlAlchemyLabRepository(session)).execute(track_slug, module_slug, lab_slug)
    return LabDetailOut.model_validate(lab, from_attributes=True)


@router.post(
    "/labs/{lab_id}/steps/{step_id}/check",
    response_model=LabSubmissionOut,
    status_code=status.HTTP_201_CREATED,
)
async def submit_lab_step_check(
    lab_id: UUID,
    step_id: UUID,
    payload: LabStepCheckRequest,
    session: DbSession,
    credentials: BearerCredentials,
    profile_cases: ProfileCases,
) -> LabSubmissionOut:
    if credentials is None:
        raise InvalidAccessTokenError()
    user = await profile_cases.get_profile.execute(credentials.credentials)
    submission = await SubmitLabStepCheck(SqlAlchemyLabRepository(session)).execute(
        user.id, lab_id, step_id, payload.results, payload.duration_ms
    )
    await session.commit()
    return LabSubmissionOut.model_validate(submission, from_attributes=True)
