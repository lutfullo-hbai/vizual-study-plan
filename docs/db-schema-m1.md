# M1 DB Schema (initial)

Jadvallar:

- `users` — foydalanuvchi (soft delete)
- `tracks` — yo'nalish/phase
- `modules` — modul (track ichida)
- `lessons` — dars (module ichida)
- `lesson_translations` — dars matni (uz/ru/en)
- `scenes` — deklarativ sahna config (`jsonb`)
- `quiz_questions` / `quiz_choices` — quiz
- `glossary_terms` — terminlar (locale bo'yicha)
- `enrollments` — user trackga yozilishi
- `progress_events` — progress event log (`jsonb` payload)

Qoidalar:

- UUID PK (`uuid7` application default)
- `created_at`, `updated_at` (`timestamptz`)
- FK indekslari mavjud
- `CHECK` constraintlar (role/status/locale/kind)
- soft delete: `users`, `tracks`, `modules`, `lessons`
- `users.daily_goal_lessons` defaults to 1 and must be positive
