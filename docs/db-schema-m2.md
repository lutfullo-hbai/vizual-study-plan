# M2 Catalog Metadata

The first M2-01 migration extends existing catalog tables without changing
legacy fields used by current catalog reads.

## Catalog metadata

- `tracks` gains optional `icon` and `status` (`draft` or `published`).
- `modules` gains optional `estimated_minutes` and `level`, plus `status`.
  `level` is limited to `beginner`, `intermediate`, or `advanced`.
- `lessons` gains optional `content_path`, `content_hash`, and `scene_key`,
  plus positive `version` and `status`.
- Existing `is_published` values are copied into the new `status` columns.
  Existing API reads continue to use `is_published` until later catalog work
  switches the source of truth.

The migration can be downgraded, but downgrading removes the newly added
catalog metadata.
