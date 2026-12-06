import uuid

from app.infrastructure.db.models import uuid_pk


def test_uuid_pk_generates_rfc_9562_version_7_uuid() -> None:
    value = uuid_pk()

    assert value.version == 7
    assert value.variant == uuid.RFC_4122
