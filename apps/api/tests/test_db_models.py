import uuid

from app.infrastructure.db.base import Base
from app.infrastructure.db.models import uuid_pk


def test_uuid_pk_generates_rfc_9562_version_7_uuid() -> None:
    value = uuid_pk()

    assert value.version == 7
    assert value.variant == uuid.RFC_4122


def test_catalog_schema_models_are_registered_for_alembic() -> None:
    assert {
        "track_translations",
        "module_translations",
        "lesson_prerequisites",
        "content_imports",
    }.issubset(Base.metadata.tables)
    assert {"icon", "status"}.issubset(Base.metadata.tables["tracks"].c.keys())
    assert {"level", "estimated_minutes", "status"}.issubset(
        Base.metadata.tables["modules"].c.keys()
    )
    assert {"content_path", "content_hash", "scene_key", "version", "status"}.issubset(
        Base.metadata.tables["lessons"].c.keys()
    )
