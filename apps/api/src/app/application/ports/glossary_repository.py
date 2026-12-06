from typing import Protocol

from app.application.dto.glossary import GlossaryEntry, GlossaryPage


class GlossaryRepository(Protocol):
    async def list_terms(self, locale: str, cursor: str | None, limit: int) -> GlossaryPage: ...

    async def get_term(self, slug: str, locale: str) -> GlossaryEntry: ...
