from uuid import uuid4

import jwt
import pytest
from pydantic import ValidationError

from app.core.config import Settings, settings
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)


def test_argon2_password_hash_verifies_without_storing_plaintext() -> None:
    password = "correct-horse-battery-staple"
    password_hash = hash_password(password)

    assert password_hash.startswith("$argon2")
    assert password_hash != password
    assert verify_password(password, password_hash)
    assert not verify_password("wrong-password", password_hash)
    assert not verify_password(password, "not-a-password-hash")


def test_access_token_encodes_user_id_and_rejects_refresh_tokens() -> None:
    user_id = uuid4()
    access_token = create_access_token(str(user_id))
    refresh_token = jwt.encode(
        {"sub": str(user_id), "type": "refresh"},
        settings.jwt_secret.get_secret_value(),
        algorithm="HS256",
    )

    assert decode_access_token(access_token) == user_id
    try:
        decode_access_token(refresh_token)
    except jwt.InvalidTokenError:
        pass
    else:
        raise AssertionError("A refresh token must not be accepted as an access token.")


def test_refresh_tokens_are_stored_as_one_way_hashes() -> None:
    token = "opaque-refresh-token"

    assert hash_refresh_token(token) != token
    assert hash_refresh_token(token) == hash_refresh_token(token)


def test_production_settings_reject_the_development_jwt_secret() -> None:
    with pytest.raises(ValidationError):
        Settings(app_env="production", jwt_secret="local-development-key-not-for-production")
