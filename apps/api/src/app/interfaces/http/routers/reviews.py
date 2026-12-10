from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.use_cases.reviews import GradeReview, ListDueReviews
from app.domain.exceptions.auth import InvalidAccessTokenError
from app.infrastructure.db.repositories.review_repository import SqlAlchemyReviewRepository
from app.infrastructure.db.session import get_db_session
from app.interfaces.http.dependencies import UserProfileUseCases, get_user_profile_use_cases
from app.interfaces.http.schemas.review import GradeReviewRequest, ReviewCardOut

router = APIRouter(prefix="/api/v1", tags=["reviews"])
DbSession = Annotated[AsyncSession, Depends(get_db_session)]
bearer_scheme = HTTPBearer(auto_error=False)
BearerCredentials = Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)]
ProfileCases = Annotated[UserProfileUseCases, Depends(get_user_profile_use_cases)]


async def _current_user_id(credentials: BearerCredentials, profile_cases: ProfileCases) -> UUID:
    if credentials is None:
        raise InvalidAccessTokenError()
    user = await profile_cases.get_profile.execute(credentials.credentials)
    return user.id


@router.get("/users/me/reviews/due", response_model=list[ReviewCardOut])
async def list_due_reviews(
    session: DbSession,
    credentials: BearerCredentials,
    profile_cases: ProfileCases,
) -> list[ReviewCardOut]:
    user_id = await _current_user_id(credentials, profile_cases)
    cards = await ListDueReviews(SqlAlchemyReviewRepository(session)).execute(user_id)
    return [ReviewCardOut.model_validate(card, from_attributes=True) for card in cards]


@router.post("/users/me/reviews/{question_id}/grade", response_model=ReviewCardOut)
async def grade_review(
    question_id: UUID,
    payload: GradeReviewRequest,
    session: DbSession,
    credentials: BearerCredentials,
    profile_cases: ProfileCases,
) -> ReviewCardOut:
    user_id = await _current_user_id(credentials, profile_cases)
    card = await GradeReview(SqlAlchemyReviewRepository(session)).execute(
        user_id, question_id, payload.quality
    )
    await session.commit()
    return ReviewCardOut.model_validate(card, from_attributes=True)
