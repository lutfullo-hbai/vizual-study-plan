class CatalogNotFoundError(Exception):
    def __init__(self, resource: str, slug: str) -> None:
        self.resource = resource
        self.slug = slug
        super().__init__(f"{resource} not found: {slug}")
