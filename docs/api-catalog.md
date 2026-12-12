# Catalog API

List endpoints return a cursor page:

```json
{
  "items": [],
  "next_cursor": "2:intro"
}
```

Send `next_cursor` as `cursor` to fetch the next page. Results sort by
`order_no`, then slug. `limit` defaults to 20 and must be between 1 and 100.
Cursors are opaque to clients.

All catalog endpoints accept `locale=uz|ru|en` (default `uz`). The response
uses the requested translation when it exists and falls back to the Uzbek
source otherwise. Legacy catalog columns remain the fallback for tracks and
modules.

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/v1/tracks?locale=&cursor=&limit=` | List published tracks. |
| `GET` | `/api/v1/tracks/{track_slug}?locale=` | Get a track. |
| `GET` | `/api/v1/tracks/{track_slug}/modules?locale=&cursor=&limit=` | List modules in a track. |
| `GET` | `/api/v1/tracks/{track_slug}/modules/{module_slug}?locale=` | Get a module within a track. |
| `GET` | `/api/v1/tracks/{track_slug}/modules/{module_slug}/lessons?locale=&cursor=&limit=` | List lessons in a module. |
| `GET` | `/api/v1/tracks/{track_slug}/modules/{module_slug}/lessons/{lesson_slug}?locale=` | Get lesson metadata and localized MDX. |
| `GET` | `/api/v1/modules/{module_slug}/lessons?locale=&cursor=&limit=` | List lessons in a module. |

Results include published, non-deleted content only. Missing parent resources
return the standard `application/problem+json` not-found response. The
track-scoped paths are canonical because module slugs are unique only within
their parent track; the original lesson-list path remains available for
compatibility and returns `409` if a module slug matches multiple tracks.
