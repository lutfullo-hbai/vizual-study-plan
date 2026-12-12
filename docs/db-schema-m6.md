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

## API (M6-04b)

- `GET /tracks/{track}/modules/{module}/labs` — lab summaries with step counts.
- `GET /tracks/{track}/modules/{module}/labs/{lab}` — lab detail with ordered steps and checker payloads.
- `POST /labs/{lab_id}/steps/{step_id}/check` (auth) — records a submission from client-computed test results (stage-1 Pyodide execution, same contract as practice checks): unknown test names are rejected, `passed` requires every checker test to pass.

## Checker engine (M6-07)

Stage-1 execution stays in the browser (Pyodide); the server owns the
checker contract in `app/application/checker.py`:

- `parse_checker` turns stored payloads into typed specs: pyodide tests
  (`{name, code}` asserts) or terminal expected commands.
- `build_pyodide_snippet` mirrors the browser harness format
  (`exec` per test, `PASS::`/`FAIL::` markers); `parse_pyodide_output`
  aggregates marker lines back into per-test results.
- Practice and lab check endpoints validate reported results against the
  parsed spec (`evaluate_results`).

When the server sandbox lands (M6-09), it executes the same snippet
server-side behind the same endpoints; clients keep reporting code, not
self-graded outcomes.

## Worker queue (M6-08)

Async practice checks run on an arq worker (`app/worker.py`, Redis queue,
`make worker` / compose `worker` service):

- `POST /practice-tasks/{task_id}/check-async` (auth) enqueues
  `check_practice_submission(user_id, task_id, code)` and returns a job id.
- The worker loads the task's tests, executes the shared checker snippet
  in the subprocess sandbox (M6-09a), and stores the outcome as the job
  result.
- `GET /practice-checks/{job_id}` (auth, owner-only) polls job status and
  returns passed/results/error once complete.

## RAG content index (M7-03a)

Migration `20261206_0013` enables pgvector and adds `content_embeddings`:
one row per chunk of a lesson translation (`lesson_id`, `locale`,
`chunk_index` unique), the chunk `content` text, and a 1536-dimension
`embedding` column with an HNSW cosine index. Chunking is
paragraph-aware (`application/use_cases/chunking.py`); embeddings come
through the `EmbeddingPort` (deterministic hashed fake locally, provider
adapter in M7-03b). Deleting a lesson cascades its chunks.

Indexing (M7-03b): `make index-content` (re)embeds every published lesson
translation. Provider embeddings use `LLM_EMBEDDING_MODEL`
(text-embedding-3-small, 1536 dims); without an API key the deterministic
hashed fake adapter is used for local development.

## Tutor conversations (M7-04a)

Migration `20261206_0014` adds `tutor_conversations` (owner, optional
lesson context) and `tutor_messages` (role checked to
system/user/assistant, non-empty content, `tokens_used`, and the
`prompt_version` that produced assistant replies). Messages are indexed
by `(conversation_id, created_at)` for history replay; deleting a
conversation cascades its messages.
