import type { PyodideInterface } from "pyodide";

const PYODIDE_VERSION = "314.0.8";
const PYODIDE_INDEX_URL = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`;
const PYODIDE_MJS_URL = `${PYODIDE_INDEX_URL}pyodide.mjs`;

interface RunRequest {
  id: number;
  code: string;
}

type WorkerScope = {
  onmessage: ((event: MessageEvent<RunRequest>) => void) | null;
  postMessage(message: unknown): void;
};

const scope = self as unknown as WorkerScope;

let ready: Promise<PyodideInterface> | null = null;

async function loadPyodideFromCdn(): Promise<PyodideInterface> {
  const pyodideModule = (await import(
    /* @vite-ignore webpackIgnore: true */ PYODIDE_MJS_URL
  )) as {
    loadPyodide: (options: { indexURL: string }) => Promise<PyodideInterface>;
  };
  return pyodideModule.loadPyodide({ indexURL: PYODIDE_INDEX_URL });
}

function getPyodide(): Promise<PyodideInterface> {
  ready ??= loadPyodideFromCdn();
  return ready;
}

getPyodide().then(
  () => scope.postMessage({ type: "ready", ok: true }),
  (error: unknown) =>
    scope.postMessage({
      type: "ready",
      ok: false,
      error: error instanceof Error ? error.message : String(error),
    }),
);

scope.onmessage = async (event) => {
  const { id, code } = event.data;
  try {
    const pyodide = await getPyodide();
    const lines: string[] = [];
    pyodide.setStdout({
      batched: (text: string) => {
        lines.push(text);
      },
    });
    await pyodide.runPythonAsync(code);
    scope.postMessage({
      id,
      stdout: lines.length > 0 ? `${lines.join("\n")}\n` : "",
      error: null,
    });
  } catch (error) {
    scope.postMessage({
      id,
      stdout: "",
      error: error instanceof Error ? error.message : String(error),
    });
  }
};
