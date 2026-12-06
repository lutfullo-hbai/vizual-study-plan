# Health API

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health/live` | Confirms the API process is running; does not check dependencies. |
| `GET` | `/health/ready` | Checks PostgreSQL and Redis availability before serving traffic. |

Readiness returns `200` with `{"status":"ready"}` when both dependencies respond.
It returns `503` with `{"status":"not_ready"}` if either check fails.
The same endpoints are also available under `/api/v1`.
