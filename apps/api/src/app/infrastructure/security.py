from uuid import UUID

import jwt

from app.application.ports.auth import SecurityProvider
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    hash_refresh_token,
    new_refresh_token,
    verify_password,
)
from app.domain.exceptions.auth import InvalidAccessTokenError


class DefaultSecurityProvider:
    def hash_password(self, password: str) -> str:
        return hash_password(password)

    def verify_password(self, password: str, encoded: str) -> bool:
        return verify_password(password, encoded)

    def create_access_token(self, subject: str) -> str:
        return create_access_token(subject)

    def decode_access_token(self, token: str) -> UUID:
        try:
            return decode_access_token(token)
        except jwt.InvalidTokenError as exc:
            raise InvalidAccessTokenError() from exc

    def new_refresh_token(self) -> str:
        return new_refresh_token()

    def hash_refresh_token(self, token: str) -> str:
        return hash_refresh_token(token)


def provide_security() -> SecurityProvider:
    return DefaultSecurityProvider()
