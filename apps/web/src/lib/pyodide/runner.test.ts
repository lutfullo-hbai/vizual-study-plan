import { describe, expect, it, vi } from "vitest";
import { createPythonRunner, type PythonWorkerLike } from "./runner";

class FakeWorker implements PythonWorkerLike {
  sent: { id: number; code: string }[] = [];
  terminated = false;
  onmessage: ((event: { data: unknown }) => void) | null = null;
  onerror: ((event: { message?: string }) => void) | null = null;

  constructor() {
    queueMicrotask(() => {
      this.onmessage?.({ data: { type: "ready", ok: true } });
    });
  }

  postMessage(message: unknown): void {
    const request = message as { id: number; code: string };
    this.sent.push(request);
    if (request.code.includes("never-respond")) {
      return;
    }
    queueMicrotask(() => {
      if (request.code.includes("raise")) {
        this.onmessage?.({
          data: {
            id: request.id,
            stdout: "",
            error: "NameError: name 'x' is not defined",
          },
        });
      } else {
        this.onmessage?.({
          data: { id: request.id, stdout: "hello\n", error: null },
        });
      }
    });
  }

  terminate(): void {
    this.terminated = true;
  }
}

function fakeFactory() {
  const workers: FakeWorker[] = [];
  const factory = () => {
    const worker = new FakeWorker();
    workers.push(worker);
    return worker;
  };
  return { factory, workers };
}

describe("createPythonRunner", () => {
  it("resolves stdout from the worker", async () => {
    const { factory } = fakeFactory();
    const runner = createPythonRunner(factory);

    await expect(runner.run("print('hello')")).resolves.toEqual({
      stdout: "hello\n",
      error: null,
      timedOut: false,
    });
  });

  it("returns worker errors without rejecting", async () => {
    const { factory } = fakeFactory();
    const runner = createPythonRunner(factory);

    const result = await runner.run("raise NameError('x')");

    expect(result.error).toContain("NameError");
    expect(result.timedOut).toBe(false);
  });

  it("times out, terminates the worker and uses a fresh one next time", async () => {
    const { factory, workers } = fakeFactory();
    const runner = createPythonRunner(factory);

    const timedOut = await runner.run("never-respond", { timeoutMs: 20 });

    expect(timedOut.timedOut).toBe(true);
    expect(workers[0].terminated).toBe(true);

    const next = await runner.run("print('hello')");
    expect(next.stdout).toBe("hello\n");
    expect(workers).toHaveLength(2);
  });

  it("serializes concurrent runs", async () => {
    const { factory, workers } = fakeFactory();
    const runner = createPythonRunner(factory);
    const onPost = vi.fn();

    const first = runner.run("first");
    const second = runner.run("second");
    void first.then(() => onPost(workers[0].sent.map((item) => item.code)));

    await Promise.all([first, second]);

    expect(workers[0].sent.map((item) => item.code)).toEqual([
      "first",
      "second",
    ]);
    expect(onPost).toHaveBeenCalledWith(["first"]);
  });
});
