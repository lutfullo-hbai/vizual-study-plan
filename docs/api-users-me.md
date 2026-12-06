# Current-user profile API

Both endpoints require an access token in the `Authorization: Bearer` header.

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/v1/users/me` | Return the authenticated user's public profile. |
| `PATCH` | `/api/v1/users/me` | Update one or more profile fields. |

PATCH accepts `display_name`, `locale` (`uz`, `ru`, or `en`), and
`daily_goal_lessons`. The goal defaults to one lesson and must be positive.
Unknown fields and empty PATCH requests are rejected. Password hashes are never
included in the profile response.
