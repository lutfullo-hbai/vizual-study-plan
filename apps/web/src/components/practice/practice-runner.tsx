"use client";

import { useState } from "react";
import { useTranslations } from "next-intl";
import { runPython, type PythonRunResult } from "@/lib/pyodide/runner";
import { Button } from "@/components/ui/button";

export function PracticeRunner({ starterCode }: { starterCode: string }) {
  const t = useTranslations("Practice");
  const [code, setCode] = useState(starterCode);
  const [result, setResult] = useState<PythonRunResult | null>(null);
  const [running, setRunning] = useState(false);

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
      <label htmlFor="practice-code">{t("codeLabel")}</label>
      <textarea
        id="practice-code"
        className="practice-code"
        value={code}
        rows={6}
        spellCheck={false}
        onChange={(event) => setCode(event.target.value)}
      />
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
