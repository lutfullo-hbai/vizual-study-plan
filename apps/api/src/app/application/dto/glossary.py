from dataclasses import dataclass

from app.application.dto.catalog import CursorPage

GLOSSARY_CURSOR_PATTERN = r"^[a-z0-9]+(?:-[a-z0-9]+)*$"


@dataclass(frozen=True)
class GlossaryEntry:
    slug: str
    locale: str
    term: str
    kid_definition: str
    formal_definition: str


GlossaryPage = CursorPage[GlossaryEntry]
