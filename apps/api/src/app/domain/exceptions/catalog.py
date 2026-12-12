class CatalogNotFoundError(Exception):
    def __init__(self, resource: str, slug: str) -> None:
        self.resource = resource
        self.slug = slug
        super().__init__(f"{resource} not found: {slug}")


class CatalogAmbiguousError(Exception):
    def __init__(self, resource: str, slug: str) -> None:
        self.resource = resource
        self.slug = slug
        super().__init__(f"{resource} slug is ambiguous: {slug}; use a track-scoped path")
