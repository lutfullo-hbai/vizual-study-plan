from uuid import UUID


class ContentImportConflictError(Exception):
    def __init__(self, detail: str) -> None:
        super().__init__(detail)


class ContentImportFailedError(Exception):
    def __init__(self, import_id: UUID, detail: str) -> None:
        self.import_id = import_id
        super().__init__(detail)


class ContentImportSourceError(Exception):
    pass
