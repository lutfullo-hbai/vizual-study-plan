from app.application.dto.glossary import GlossaryEntry
from app.application.ports.glossary_repository import GlossaryRepository


class GetGlossaryTerm:
    def __init__(self, glossary: GlossaryRepository) -> None:
        self._glossary = glossary

    async def execute(self, slug: str, locale: str) -> GlossaryEntry:
        return await self._glossary.get_term(slug, locale)
