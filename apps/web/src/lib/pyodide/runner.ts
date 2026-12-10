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

interface RunRequest {
  id: number;
  code: string;
}

interface RunResponse {
  id: number;
  stdout: string;
  error: string | null;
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

/**
 * Serialized Python runner backed by a Web Worker. Runs are queued one at a
 * time; a run that exceeds its timeout terminates the worker (the next run
 * starts a fresh one) and resolves with `timedOut: true`.
 */
export function createPythonRunner(
  workerFactory: PythonWorkerFactory = createBrowserWorker,
) {
  let worker: PythonWorkerLike | null = null;
  let nextId = 1;
  let queue: Promise<unknown> = Promise.resolve();

  function ensureWorker(): PythonWorkerLike {
    if (!worker) {
      worker = workerFactory();
    }
    return worker;
  }

  function runOnce(code: string, timeoutMs: number): Promise<PythonRunResult> {
    const activeWorker = ensureWorker();
    const id = nextId;
    nextId += 1;

    return new Promise((resolve) => {
      let settled = false;
      const finish = (result: PythonRunResult) => {
        if (settled) {
          return;
        }
        settled = true;
        clearTimeout(timer);
        activeWorker.onmessage = null;
        activeWorker.onerror = null;
        resolve(result);
      };

      const timer = setTimeout(() => {
        activeWorker.terminate();
        if (worker === activeWorker) {
          worker = null;
        }
        finish({ stdout: "", error: null, timedOut: true });
      }, timeoutMs);

      activeWorker.onmessage = (event) => {
        if (!isRunResponse(event.data) || event.data.id !== id) {
          return;
        }
        finish({
          stdout: event.data.stdout,
          error: event.data.error,
          timedOut: false,
        });
      };
      activeWorker.onerror = (event) => {
        finish({
          stdout: "",
          error: event.message ?? "Worker error",
          timedOut: false,
        });
      };

      const request: RunRequest = { id, code };
      activeWorker.postMessage(request);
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
