class AuthError(Exception):
    pass


class EmailAlreadyExistsError(AuthError):
    def __init__(self) -> None:
        super().__init__("An account with this email already exists.")


class InvalidCredentialsError(AuthError):
    def __init__(self) -> None:
        super().__init__("The email or password is incorrect.")


class InvalidRefreshTokenError(AuthError):
    def __init__(self) -> None:
        super().__init__("The refresh token is invalid or expired.")


class InvalidAuthOriginError(AuthError):
    def __init__(self) -> None:
        super().__init__("The request origin is not allowed.")


class InvalidAccessTokenError(AuthError):
    def __init__(self) -> None:
        super().__init__("The access token is invalid or expired.")


class AdminAccessRequiredError(AuthError):
    def __init__(self) -> None:
        super().__init__("Administrator access is required.")


class UserNotFoundError(AuthError):
    def __init__(self) -> None:
        super().__init__("The requested user was not found.")
