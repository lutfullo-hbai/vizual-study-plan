from pathlib import Path

from app.application.dto.content_import import LessonBundle
from app.domain.exceptions.import_history import ContentImportSourceError
from app.scripts.content_source import ContentImportError, load_content


class MountedContentSource:
    def __init__(self, root: Path) -> None:
        self._root = root

    def load(self) -> list[LessonBundle]:
        try:
            return load_content(self._root)
        except ContentImportError as error:
            raise ContentImportSourceError(str(error)) from error
