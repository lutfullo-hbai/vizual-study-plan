export interface PythonRunResult {
  stdout: string;
  error: string | null;
  timedOut: boolean;
}

export interface PythonWorkerLike {
  postMessage(message: unknown): void;
  terminate(): void;
  onmessage: ((event: { data: unknown }) => void) | null;
  onerror: ((event: { message?: string }) => void) | null;
}

export type PythonWorkerFactory = () => PythonWorkerLike;

export const DEFAULT_TIMEOUT_MS = 5000;
export const LOAD_TIMEOUT_MS = 60_000;

interface RunRequest {
  id: number;
  code: string;
}

interface RunResponse {
  id: number;
  stdout: string;
  error: string | null;
}

interface ReadyMessage {
  type: "ready";
  ok: boolean;
  error?: string;
}

interface PendingRun {
  resolve: (result: PythonRunResult) => void;
  timer: ReturnType<typeof setTimeout>;
}

function createBrowserWorker(): PythonWorkerLike {
  return new Worker(new URL("./pyodide.worker.ts", import.meta.url), {
    type: "module",
  }) as PythonWorkerLike;
}

function isRunResponse(value: unknown): value is RunResponse {
  if (typeof value !== "object" || value === null) {
    return false;
  }
  const record = value as Record<string, unknown>;
  return (
    typeof record.id === "number" &&
    typeof record.stdout === "string" &&
    (record.error === null || typeof record.error === "string")
  );
}

function isReadyMessage(value: unknown): value is ReadyMessage {
  return (
    typeof value === "object" &&
    value !== null &&
    (value as Record<string, unknown>).type === "ready" &&
    typeof (value as Record<string, unknown>).ok === "boolean"
  );
}

/**
 * Serialized Python runner backed by a Web Worker. The worker signals when
 * Pyodide has loaded; the per-run timeout only applies to execution after
 * that. A timed-out (or failed-to-load) run terminates the worker and the
 * next run starts a fresh one. Concurrent runs share the same loading phase.
 */
export function createPythonRunner(
  workerFactory: PythonWorkerFactory = createBrowserWorker,
) {
  let worker: PythonWorkerLike | null = null;
  let readyPromise: Promise<void> | null = null;
  let readySettler: {
    resolve: () => void;
    reject: (error: Error) => void;
  } | null = null;
  let nextId = 1;
  let queue: Promise<unknown> = Promise.resolve();
  const pending = new Map<number, PendingRun>();

  function resetWorker(): void {
    worker?.terminate();
    worker = null;
    readyPromise = null;
    readySettler = null;
    for (const entry of pending.values()) {
      clearTimeout(entry.timer);
    }
    pending.clear();
  }

  function handleMessage(data: unknown): void {
    if (isReadyMessage(data)) {
      if (data.ok) {
        readySettler?.resolve();
      } else {
        readySettler?.reject(new Error(data.error ?? "Pyodide failed to load"));
      }
      readySettler = null;
      return;
    }
    if (isRunResponse(data)) {
      const entry = pending.get(data.id);
      if (entry) {
        pending.delete(data.id);
        clearTimeout(entry.timer);
        entry.resolve({
          stdout: data.stdout,
          error: data.error,
          timedOut: false,
        });
      }
    }
  }

  function ensureWorker(): { active: PythonWorkerLike; ready: Promise<void> } {
    if (!worker) {
      worker = workerFactory();
      const active = worker;
      readyPromise = new Promise<void>((resolve, reject) => {
        readySettler = { resolve, reject };
      });
      active.onmessage = (event) => handleMessage(event.data);
      active.onerror = (event) => {
        const error = new Error(event.message ?? "Worker error");
        readySettler?.reject(error);
        readySettler = null;
        for (const entry of pending.values()) {
          clearTimeout(entry.timer);
          entry.resolve({ stdout: "", error: error.message, timedOut: false });
        }
        pending.clear();
        resetWorker();
      };
    }
    return { active: worker, ready: readyPromise as Promise<void> };
  }

  async function runOnce(
    code: string,
    timeoutMs: number,
  ): Promise<PythonRunResult> {
    const { active, ready } = ensureWorker();
    try {
      await Promise.race([
        ready,
        new Promise<never>((_, reject) =>
          setTimeout(
            () => reject(new Error("Pyodide load timed out")),
            LOAD_TIMEOUT_MS,
          ),
        ),
      ]);
    } catch (error) {
      resetWorker();
      return {
        stdout: "",
        error: error instanceof Error ? error.message : String(error),
        timedOut: false,
      };
    }
    if (worker !== active) {
      return { stdout: "", error: "Worker was reset", timedOut: false };
    }

    const id = nextId;
    nextId += 1;
    return new Promise((resolve) => {
      const timer = setTimeout(() => {
        pending.delete(id);
        resetWorker();
        resolve({ stdout: "", error: null, timedOut: true });
      }, timeoutMs);
      pending.set(id, { resolve, timer });
      const request: RunRequest = { id, code };
      active.postMessage(request);
    });
  }

  return {
    run(
      code: string,
      options: { timeoutMs?: number } = {},
    ): Promise<PythonRunResult> {
      const timeoutMs = options.timeoutMs ?? DEFAULT_TIMEOUT_MS;
      const task = queue.then(() => runOnce(code, timeoutMs));
      queue = task.catch(() => undefined);
      return task;
    },
  };
}

let sharedRunner: ReturnType<typeof createPythonRunner> | null = null;

/** Process-wide runner used by UI components. */
export function runPython(
  code: string,
  options: { timeoutMs?: number } = {},
): Promise<PythonRunResult> {
  sharedRunner ??= createPythonRunner();
  return sharedRunner.run(code, options);
}
