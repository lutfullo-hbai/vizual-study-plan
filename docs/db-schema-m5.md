# M5 Learning Schema

Migration `20261206_0007` adds the assessment and progress tables described
in the project plan. Legacy tables from the initial schema (`quiz_questions`,
`quiz_choices`, `progress_events`, `enrollments`) are left untouched until
readers switch over; retiring them is a separate contract step.

## Quizzes

- `quizzes` — one quiz per lesson (`lesson_id` unique), `pass_score`
  percent between 0 and 100 (default 70).
- `questions` — ordered by `order_no` within a quiz (unique per quiz).
  `type` is one of `single`, `multiple`, `true_false`, `short_text`
  (matching the shared content schema). `payload` jsonb holds
  type-specific data (e.g. ordering items); `explanation` is shown after
  answering.
- `question_options` — ordered choices with `is_correct`; text must be
  non-empty, ordered uniquely per question.

Quiz content is imported from each lesson's `quiz.yaml` (import wiring
lands with the quiz backend in M5-03).

## Attempts and progress

- `quiz_attempts` — one row per submitted attempt: `score` percent
  (0..100), `answers` jsonb keyed by question id, `submitted_at`.
  Indexed by `(user_id, quiz_id, submitted_at DESC)`.
- `lesson_progress` — composite PK `(user_id, lesson_id)`; `status` is
  `not_started`, `in_progress`, or `completed`; `started_at`,
  `completed_at`, accumulated `time_spent_s` seconds, and the nullable
  `feynman_text` reflection (M5-08) saved from the lesson page.

Deleting a lesson cascades to its quiz, questions, options, attempts, and
progress rows. Deleting a user cascades their attempts and progress.

## Streaks and achievements (M5-06a)

Migration `20261206_0008` adds:

- `achievements` — definitions keyed by unique `code`, with `title` and a
  `condition` jsonb describing the earning rule.
- `user_achievements` — one earn row per `(user_id, achievement_id)` pair
  (unique), with `earned_at`.
- `streaks` — one row per user (`user_id` PK): `current` and `longest`
  streak lengths (with `longest >= current` enforced) and
  `last_active_date` driving consecutive-day calculation.

## Review cards (M5-07a)
Migration `20261206_0009` adds `review_cards`: one card per
`(user_id, question_id)` pair with SM-2 state — `ease` (minimum 1.3),
`interval_days`, `repetitions`, and `due_at` (indexed by `(user_id, due_at)`
for the due-review query). Wrong quiz answers create a due card
automatically; grading quality 0..5 advances the card with the SM-2
algorithm implemented in `application/use_cases/sm2.py`.

## Practice tasks (M6-03)

Migration `20261206_0011` adds `practice_tasks`: one task per lesson
(`lesson_id` unique), `kind` currently only `pyodide`, `starter_code` from
`practice.py`, and `tests` jsonb — `{name, code}` assert snippets from the
optional `practice.yaml`, executed client-side in Pyodide after the
learner's code (stage 1). The check endpoint validates reported test
names against the task; server-side sandbox execution replaces
client-reported results behind the same contract in M6-09.
