"use client";

import { useEffect, useState } from "react";
import { useTranslations } from "next-intl";
import CodeMirror from "@uiw/react-codemirror";
import { python } from "@codemirror/lang-python";
import { EditorView } from "@codemirror/view";
import { runPython, type PythonRunResult } from "@/lib/pyodide/runner";
import {
  buildCheckSnippet,
  parseCheckOutput,
  type CheckResults,
} from "@/lib/pyodide/checker";
import {
  submitPracticeCheck,
  type PracticeCheckOut,
  type PracticeTestDetail,
} from "@/lib/api/practice";
import { ApiError } from "@/lib/api/client";
import { Button } from "@/components/ui/button";

export function PracticeRunner({
  starterCode,
  taskId,
  tests = [],
  onCheckResults,
}: {
  starterCode: string;
  taskId?: string;
  tests?: PracticeTestDetail[];
  onCheckResults?: (results: CheckResults) => Promise<void>;
}) {
  const t = useTranslations("Practice");
  const [code, setCode] = useState(starterCode);
  const [result, setResult] = useState<PythonRunResult | null>(null);
  const [running, setRunning] = useState(false);
  const [checking, setChecking] = useState(false);
  const [checkResults, setCheckResults] = useState<CheckResults | null>(null);
  const [checkOutcome, setCheckOutcome] = useState<PracticeCheckOut | null>(
    null,
  );
  const [checkError, setCheckError] = useState<string | null>(null);
  const [theme, setTheme] = useState<"light" | "dark">("light");

  useEffect(() => {
    const query = window.matchMedia("(prefers-color-scheme: dark)");
    const apply = () => setTheme(query.matches ? "dark" : "light");
    apply();
    query.addEventListener("change", apply);
    return () => query.removeEventListener("change", apply);
  }, []);

  async function onRun() {
    setRunning(true);
    try {
      setResult(await runPython(code));
    } finally {
      setRunning(false);
    }
  }

  async function onCheck() {
    setChecking(true);
    setCheckError(null);
    setCheckOutcome(null);
    try {
      const snippetResult = await runPython(buildCheckSnippet(code, tests));
      const parsed = snippetResult.error
        ? {}
        : parseCheckOutput(snippetResult.stdout);
      setResult(snippetResult);
      setCheckResults(parsed);
      try {
        if (onCheckResults) {
          await onCheckResults(parsed);
        } else if (taskId) {
          setCheckOutcome(
            await submitPracticeCheck(taskId, { code, results: parsed }),
          );
        }
      } catch (caught) {
        setCheckError(
          caught instanceof ApiError ? caught.detail : t("genericError"),
        );
      }
    } finally {
      setChecking(false);
    }
  }

  return (
    <div className="practice-runner">
      <span id="practice-code-label">{t("codeLabel")}</span>
      <div
        className="practice-code-editor"
        role="group"
        aria-labelledby="practice-code-label"
      >
        <CodeMirror
          value={code}
          height="180px"
          theme={theme}
          extensions={[
            python(),
            EditorView.contentAttributes.of({ "aria-label": t("codeLabel") }),
          ]}
          basicSetup={{ lineNumbers: true, foldGutter: false }}
          onChange={(value) => setCode(value)}
        />
      </div>
      <div className="practice-actions">
        <Button onClick={onRun} disabled={running || checking}>
          {running ? t("running") : t("run")}
        </Button>
        {tests.length > 0 ? (
          <Button
            variant="secondary"
            onClick={onCheck}
            disabled={checking || running}
          >
            {checking ? t("running") : t("check")}
          </Button>
        ) : null}
      </div>
      {result ? (
        <div className="practice-output-wrap">
          <p className="practice-output-label">{t("output")}</p>
          {result.timedOut ? (
            <pre className="practice-output practice-error" aria-live="polite">
              {t("timeoutError")}
            </pre>
          ) : result.error ? (
            <pre className="practice-output practice-error" aria-live="polite">
              {result.error}
            </pre>
          ) : (
            <pre className="practice-output" aria-live="polite">
              {result.stdout || ""}
            </pre>
          )}
        </div>
      ) : null}
      {checkResults ? (
        <div className="practice-tests">
          <ul>
            {tests.map((test) => {
              const passed = checkResults[test.name] ?? false;
              return (
                <li key={test.name} className={passed ? "passed" : "failed"}>
                  <span aria-hidden="true">{passed ? "✓" : "✗"}</span>{" "}
                  {test.name}
                </li>
              );
            })}
          </ul>
          {checkOutcome ? (
            <p className="practice-check-summary" role="status">
              {checkOutcome.passed ? t("passed") : t("failed")}
            </p>
          ) : null}
          {checkError ? (
            <p className="form-error" role="alert">
              {checkError}
            </p>
          ) : null}
        </div>
      ) : null}
    </div>
  );
}
