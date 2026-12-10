# M6 Labs Schema

Migration `20261206_0012` adds laboratory tables. Lab definitions are
authored content (seeded/imported by later tasks); this migration only
creates the structures and constraints.

## Labs

- `labs` — one lab per `(module_id, slug)` pair. `slug` must be kebab-case.
  `difficulty` is `beginner`, `intermediate`, or `advanced`.
  `runner_kind` declares how step code runs: `pyodide` (browser, stage 1)
  or `terminal` (terminal simulator labs).
- `lab_steps` — ordered steps (`order_no` unique per lab) with a text
  `instruction` and a `checker` jsonb. The checker shape is interpreted by
  the lab UI/engine: pyodide steps carry `tests: [{name, code}]` asserts
  (plus optional hint levels), terminal steps carry expected commands.
- `lab_submissions` — one row per submitted check: `status` is `passed` or
  `failed`, `result` jsonb stores per-test outcomes, `duration_ms` is
  nullable. Multiple submissions per step are kept as history.

Deleting a module cascades to its labs; deleting a lab cascades to its
steps and submissions.
