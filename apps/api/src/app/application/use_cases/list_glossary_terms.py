from app.application.dto.glossary import GlossaryPage
from app.application.ports.glossary_repository import GlossaryRepository


class ListGlossaryTerms:
    def __init__(self, glossary: GlossaryRepository) -> None:
        self._glossary = glossary

    async def execute(self, locale: str, cursor: str | None, limit: int) -> GlossaryPage:
        return await self._glossary.list_terms(locale, cursor, limit)
