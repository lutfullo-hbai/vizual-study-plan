from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto.glossary import GLOSSARY_CURSOR_PATTERN
from app.application.use_cases.get_glossary_term import GetGlossaryTerm
from app.application.use_cases.list_glossary_terms import ListGlossaryTerms
from app.infrastructure.db.repositories.glossary_repository import SqlAlchemyGlossaryRepository
from app.infrastructure.db.session import get_db_session
from app.interfaces.http.schemas.catalog import CursorPageOut
from app.interfaces.http.schemas.glossary import GlossaryTermOut

router = APIRouter(prefix="/api/v1/glossary", tags=["glossary"])
DbSession = Annotated[AsyncSession, Depends(get_db_session)]
Locale = Annotated[Literal["uz", "ru", "en"], Query()]
Cursor = Annotated[str | None, Query(pattern=GLOSSARY_CURSOR_PATTERN)]
Limit = Annotated[int, Query(ge=1, le=100)]


def _repo(session: DbSession) -> SqlAlchemyGlossaryRepository:
    return SqlAlchemyGlossaryRepository(session)


@router.get("", response_model=CursorPageOut[GlossaryTermOut])
async def list_glossary_terms(
    session: DbSession,
    locale: Locale = "uz",
    cursor: Cursor = None,
    limit: Limit = 20,
) -> CursorPageOut[GlossaryTermOut]:
    page = await ListGlossaryTerms(_repo(session)).execute(locale, cursor, limit)
    return CursorPageOut[GlossaryTermOut](
        items=[GlossaryTermOut.model_validate(item, from_attributes=True) for item in page.items],
        next_cursor=page.next_cursor,
    )


@router.get("/{slug}", response_model=GlossaryTermOut)
async def get_glossary_term(
    slug: str,
    session: DbSession,
    locale: Locale = "uz",
) -> GlossaryTermOut:
    item = await GetGlossaryTerm(_repo(session)).execute(slug, locale)
    return GlossaryTermOut.model_validate(item, from_attributes=True)
