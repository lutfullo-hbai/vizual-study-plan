# Authentication API

Passwords are hashed with Argon2. The API uses a short-lived access token and
a rotating refresh token.

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/v1/auth/register` | Create an account and start a session. |
| `POST` | `/api/v1/auth/login` | Start a session for an existing account. |
| `POST` | `/api/v1/auth/refresh` | Rotate the refresh token and issue a new access token. |
| `POST` | `/api/v1/auth/logout` | Revoke the current refresh token. |

Register and login return the access token in JSON. The refresh token is only
sent as an `HttpOnly` cookie scoped to `/api/v1/auth`; clients must send
credentials when calling refresh or logout. Refresh replaces the cookie on
every successful call. Authenticated browser requests must include an `Origin`
matching `CORS_ORIGINS`.

Set `JWT_SECRET` to a unique secret of at least 32 characters in production.
The `.env.example` value is only for development and is rejected in production.
