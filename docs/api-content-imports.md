# Admin content import API

Both routes require an active admin bearer token (`401` missing/invalid, `403` non-admin).

## Import

`POST /api/v1/admin/content/import` requires `Idempotency-Key` (8–128 chars) and JSON
`{"commit_sha":"<40-or-64 lowercase hex characters>"}`. Runs synchronously. Successful same-key/same-commit retries return the saved result; running/conflicting imports return `409`; failed source imports remain in history and return `422`.

**History:** `GET /api/v1/admin/content/imports?cursor=<uuid>&limit=20` returns `{items, next_cursor}` sorted by UUIDv7 descending. Pass `next_cursor` into the next request; `limit` defaults to 20 and must be 1–100.
