# M2 Catalog Schema

The M2-01 migrations extend existing catalog tables without changing legacy
fields used by current catalog reads.

## Catalog metadata

- `tracks` gains optional `icon` and `status` (`draft` or `published`).
- `modules` gains optional `estimated_minutes` and `level`, plus `status`.
  `level` is limited to `beginner`, `intermediate`, or `advanced`.
- `lessons` gains optional `content_path`, `content_hash`, and `scene_key`,
  plus positive `version` and `status`.
- Existing `is_published` values are copied into the new `status` columns.
  Existing API reads continue to use `is_published` until later catalog work
  switches the source of truth.

## Translations and prerequisites

- `track_translations` and `module_translations` store localized title and
  summary fields, with at most one row per entity and `uz`, `ru`, or `en` locale.
- `lesson_prerequisites` stores lesson-to-lesson dependencies. Self-dependency
  and duplicate pairs are rejected, and both foreign keys cascade on deletion.

These migrations can be downgraded, but downgrading removes the newly added
catalog metadata, translations, and prerequisite rows.
