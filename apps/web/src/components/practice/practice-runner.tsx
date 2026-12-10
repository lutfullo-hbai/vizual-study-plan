"use client";

import { useEffect, useState } from "react";
import { useTranslations } from "next-intl";
import CodeMirror from "@uiw/react-codemirror";
import { python } from "@codemirror/lang-python";
import { EditorView } from "@codemirror/view";
import { runPython, type PythonRunResult } from "@/lib/pyodide/runner";
import { Button } from "@/components/ui/button";

export function PracticeRunner({ starterCode }: { starterCode: string }) {
  const t = useTranslations("Practice");
  const [code, setCode] = useState(starterCode);
  const [result, setResult] = useState<PythonRunResult | null>(null);
  const [running, setRunning] = useState(false);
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
        <Button onClick={onRun} disabled={running}>
          {running ? t("running") : t("run")}
        </Button>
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
    </div>
  );
}
