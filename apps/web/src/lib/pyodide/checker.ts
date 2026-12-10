import type { PracticeTestDetail as PracticeTestOut } from "@/lib/api/practice";

export type CheckResults = Record<string, boolean>;

/**
 * Builds one Pyodide snippet: learner code first, then each test assert in
 * exec() so it shares the learner's globals. Prints PASS::<name> /
 * FAIL::<name> markers parsed by parseCheckOutput.
 */
export function buildCheckSnippet(
  code: string,
  tests: PracticeTestOut[],
): string {
  const blocks = tests.map((test) => {
    const name = JSON.stringify(test.name);
    const snippet = JSON.stringify(test.code);
    return [
      "try:",
      `    exec(${snippet})`,
      `    print("PASS::" + ${name})`,
      "except Exception:",
      `    print("FAIL::" + ${name})`,
    ].join("\n");
  });
  return [code, "", ...blocks].join("\n");
}

export function parseCheckOutput(stdout: string): CheckResults {
  const results: CheckResults = {};
  for (const line of stdout.split("\n")) {
    if (line.startsWith("PASS::")) {
      results[line.slice("PASS::".length)] = true;
    } else if (line.startsWith("FAIL::")) {
      results[line.slice("FAIL::".length)] = false;
    }
  }
  return results;
}
