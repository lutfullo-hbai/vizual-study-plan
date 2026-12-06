# API rate limits

The API uses Redis-backed fixed-window limits keyed by the direct client IP.

| Request group | Limit |
|---|---|
| `/api/v1` endpoints | 60 requests per minute |
| `POST /api/v1/auth/register`, `/login`, `/refresh` | 10 requests per minute |
| Liveness and readiness endpoints | Not rate limited |

Over-limit requests return `429` with an RFC 7807 response and a `Retry-After`
header. If Redis cannot check a request, the API returns `503` rather than
skipping the limit.
