from typing import Annotated
from uuid import UUID, uuid4

from arq import create_pool
from arq.connections import ArqRedis, RedisSettings
from arq.jobs import Job
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.use_cases.practice import CheckPractice, GetPractice
from app.core.config import settings
from app.domain.exceptions.auth import InvalidAccessTokenError
from app.domain.exceptions.catalog import CatalogNotFoundError
from app.infrastructure.db.repositories.practice_repository import SqlAlchemyPracticeRepository
from app.infrastructure.db.session import get_db_session
from app.interfaces.http.dependencies import UserProfileUseCases, get_user_profile_use_cases
from app.interfaces.http.schemas.practice import (
    PracticeCheckAsyncRequest,
    PracticeCheckJobOut,
    PracticeCheckJobStatusOut,
    PracticeCheckOut,
    PracticeCheckRequest,
    PracticeTaskOut,
)

router = APIRouter(prefix="/api/v1", tags=["practice"])
DbSession = Annotated[AsyncSession, Depends(get_db_session)]
bearer_scheme = HTTPBearer(auto_error=False)
BearerCredentials = Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)]
ProfileCases = Annotated[UserProfileUseCases, Depends(get_user_profile_use_cases)]


async def get_arq_pool(request: Request) -> ArqRedis:
    pool = getattr(request.app.state, "arq_pool", None)
    if pool is None:
        pool = await create_pool(RedisSettings.from_dsn(settings.redis_url), retry=2)
        request.app.state.arq_pool = pool
    return pool


ArqPool = Annotated[ArqRedis, Depends(get_arq_pool)]


@router.get(
    "/tracks/{track_slug}/modules/{module_slug}/lessons/{lesson_slug}/practice",
    response_model=PracticeTaskOut,
)
async def get_practice(
    track_slug: str,
    module_slug: str,
    lesson_slug: str,
    session: DbSession,
) -> PracticeTaskOut:
    task = await GetPractice(SqlAlchemyPracticeRepository(session)).execute(
        track_slug, module_slug, lesson_slug
    )
    return PracticeTaskOut.model_validate(task, from_attributes=True)


@router.post("/practice-tasks/{task_id}/check", response_model=PracticeCheckOut)
async def check_practice(
    task_id: UUID,
    payload: PracticeCheckRequest,
    session: DbSession,
    credentials: BearerCredentials,
    profile_cases: ProfileCases,
) -> PracticeCheckOut:
    if credentials is None:
        raise InvalidAccessTokenError()
    await profile_cases.get_profile.execute(credentials.credentials)
    result = await CheckPractice(SqlAlchemyPracticeRepository(session)).execute(
        task_id, payload.results
    )
    return PracticeCheckOut.model_validate(result, from_attributes=True)


@router.post(
    "/practice-tasks/{task_id}/check-async",
    response_model=PracticeCheckJobOut,
    status_code=status.HTTP_202_ACCEPTED,
)
async def submit_practice_check_async(
    task_id: UUID,
    payload: PracticeCheckAsyncRequest,
    pool: ArqPool,
    credentials: BearerCredentials,
    profile_cases: ProfileCases,
) -> PracticeCheckJobOut:
    if credentials is None:
        raise InvalidAccessTokenError()
    user = await profile_cases.get_profile.execute(credentials.credentials)
    job_id = uuid4().hex
    try:
        await pool.enqueue_job(
            "check_practice_submission",
            str(user.id),
            str(task_id),
            payload.code,
            _job_id=job_id,
        )
    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Check queue is unavailable",
        ) from error
    return PracticeCheckJobOut(job_id=job_id, task_id=str(task_id), status="queued")


@router.get("/practice-checks/{job_id}", response_model=PracticeCheckJobStatusOut)
async def get_practice_check_status(
    job_id: str,
    pool: ArqPool,
    credentials: BearerCredentials,
    profile_cases: ProfileCases,
) -> PracticeCheckJobStatusOut:
    if credentials is None:
        raise InvalidAccessTokenError()
    user = await profile_cases.get_profile.execute(credentials.credentials)
    job = Job(job_id, pool)
    info = await job.info()
    if info is None:
        raise CatalogNotFoundError("practice_check", job_id)
    job_user_id = str(info.args[0]) if info.args else ""
    if job_user_id != str(user.id):
        raise CatalogNotFoundError("practice_check", job_id)
    task_id = str(info.args[1]) if len(info.args) > 1 else ""

    status_value = await job.status()
    result_info = await job.result_info()
    if result_info is None:
        return PracticeCheckJobStatusOut(job_id=job_id, task_id=task_id, status=status_value.value)
    if not result_info.success:
        return PracticeCheckJobStatusOut(
            job_id=job_id,
            task_id=task_id,
            status=status_value.value,
            passed=False,
            error=str(result_info.result)[:500],
        )
    outcome = result_info.result if isinstance(result_info.result, dict) else {}
    return PracticeCheckJobStatusOut(
        job_id=job_id,
        task_id=task_id,
        status=status_value.value,
        passed=bool(outcome.get("passed", False)),
        results={
            str(name): bool(value) for name, value in dict(outcome.get("results") or {}).items()
        },
        error=outcome.get("error") if isinstance(outcome.get("error"), str) else None,
        timed_out=bool(outcome.get("timed_out", False)),
    )
