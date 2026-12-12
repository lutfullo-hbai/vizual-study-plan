"use client";

import { useMemo, useState } from "react";
import { useTranslations } from "next-intl";
import { useLab, useSubmitLabStep } from "@/hooks/use-labs";
import type { LabStep } from "@/lib/api/labs";
import type { PracticeTestDetail } from "@/lib/api/practice";
import type { SceneDocument } from "@/lib/scenes/types";
import { PracticeRunner } from "@/components/practice/practice-runner";
import { TerminalView } from "@/components/scenes/terminal-view";
import { ProgressRing } from "@/components/progress/progress-ring";
import { Button } from "@/components/ui/button";

function stringList(value: unknown): string[] {
  if (!Array.isArray(value)) {
    return [];
  }
  return value.filter((item): item is string => typeof item === "string");
}

function testsFromChecker(step: LabStep): PracticeTestDetail[] {
  const raw = step.checker.tests;
  if (!Array.isArray(raw)) {
    return [];
  }
  return raw.flatMap((item) =>
    item &&
    typeof item === "object" &&
    typeof (item as { name?: unknown }).name === "string" &&
    typeof (item as { code?: unknown }).code === "string"
      ? [
          {
            name: (item as { name: string }).name,
            code: (item as { code: string }).code,
          },
        ]
      : [],
  );
}

function hintsFromChecker(step: LabStep): string[] {
  return stringList(step.checker.hints);
}

function starterFromChecker(step: LabStep): string {
  const starter = step.checker.starter_code;
  return typeof starter === "string" ? starter : "";
}

function terminalSceneFor(labSlug: string, step: LabStep): SceneDocument {
  const files =
    typeof step.checker.files === "string" ? step.checker.files : "";
  return {
    id: labSlug,
    actors: [{ id: "term", type: "terminal", label: files }],
    steps: [
      { caption: step.instruction, do: [{ type: "show", actor: "term" }] },
    ],
    controls: [],
  };
}

export function LabView({
  trackSlug,
  moduleSlug,
  labSlug,
}: {
  trackSlug: string;
  moduleSlug: string;
  labSlug: string;
}) {
  const t = useTranslations("Labs");
  const {
    data: lab,
    isPending,
    isError,
  } = useLab(trackSlug, moduleSlug, labSlug);
  const submit = useSubmitLabStep();
  const [stepIndex, setStepIndex] = useState(0);
  const [completedIds, setCompletedIds] = useState<ReadonlySet<string>>(
    new Set(),
  );
  const [hintLevel, setHintLevel] = useState(0);
  const [terminalError, setTerminalError] = useState<string | null>(null);
  const [enteredCommands, setEnteredCommands] = useState<string[]>([]);

  const terminalScene = useMemo(() => {
    const step = lab?.steps[stepIndex];
    return lab && step ? terminalSceneFor(lab.slug, step) : null;
  }, [lab, stepIndex]);

  if (isPending) {
    return <p>{t("loading")}</p>;
  }
  if (isError || !lab) {
    return <p role="alert">{t("loadError")}</p>;
  }

  const step = lab.steps[stepIndex];
  const hints = hintsFromChecker(step);
  const percent = lab.steps.length
    ? Math.round((completedIds.size / lab.steps.length) * 100)
    : 0;

  function markCompleted(stepId: string) {
    setCompletedIds((current) => new Set(current).add(stepId));
  }

  function selectStep(index: number) {
    setStepIndex(index);
    setHintLevel(0);
    setTerminalError(null);
    setEnteredCommands([]);
  }

  async function submitTerminalStep() {
    setTerminalError(null);
    try {
      const submission = await submit.mutateAsync({
        labId: lab!.id,
        stepId: step.id,
        results: { terminal: true },
      });
      if (submission.passed) {
        markCompleted(step.id);
      }
    } catch {
      setTerminalError(t("genericError"));
    }
  }

  return (
    <div className="lab-view">
      <div className="lab-header">
        <h1>{lab.title}</h1>
        <ProgressRing
          percent={percent}
          label={t("progress")}
          complete={percent === 100}
        />
      </div>
      <nav className="lab-steps-nav" aria-label={t("progress")}>
        {lab.steps.map((candidate, index) => (
          <Button
            key={candidate.id}
            variant={index === stepIndex ? "primary" : "secondary"}
            size="sm"
            onClick={() => selectStep(index)}
          >
            {completedIds.has(candidate.id) ? "✓ " : ""}
            {t("stepOf", { current: index + 1, total: lab.steps.length })}
          </Button>
        ))}
      </nav>

      <section
        className="lesson-block lab-step"
        aria-label={t("stepOf", {
          current: stepIndex + 1,
          total: lab.steps.length,
        })}
      >
        <h2>{step.instruction}</h2>
        {lab.runner_kind === "terminal" && terminalScene ? (
          <>
            <TerminalView
              scene={terminalScene}
              states={{ term: { visible: true, value: undefined } }}
              onCommand={(line) => {
                if (line) {
                  setEnteredCommands((current) =>
                    current.includes(line) ? current : [...current, line],
                  );
                }
              }}
            />
            <Button
              onClick={submitTerminalStep}
              disabled={
                submit.isPending ||
                !stringList(step.checker.expected_commands).every((command) =>
                  enteredCommands.includes(command),
                )
              }
            >
              {t("markComplete")}
            </Button>
          </>
        ) : (
          <PracticeRunner
            starterCode={starterFromChecker(step)}
            tests={testsFromChecker(step)}
            onCheckResults={async (results) => {
              const submission = await submit.mutateAsync({
                labId: lab.id,
                stepId: step.id,
                results,
              });
              if (submission.passed) {
                markCompleted(step.id);
              }
            }}
          />
        )}

        {hints.length > 0 ? (
          <div className="lab-hints">
            <Button
              variant="ghost"
              size="sm"
              disabled={hintLevel >= hints.length}
              onClick={() => setHintLevel((level) => level + 1)}
            >
              {t("hint")} {Math.min(hintLevel + 1, hints.length)}/{hints.length}
            </Button>
            {hintLevel > 0 ? (
              <ol>
                {hints.slice(0, hintLevel).map((hint, index) => (
                  <li key={index}>{hint}</li>
                ))}
              </ol>
            ) : null}
          </div>
        ) : null}

        {terminalError ? (
          <p className="form-error" role="alert">
            {terminalError}
          </p>
        ) : null}

        {completedIds.has(step.id) && stepIndex < lab.steps.length - 1 ? (
          <Button onClick={() => selectStep(stepIndex + 1)}>
            {t("nextStep")}
          </Button>
        ) : null}
      </section>
    </div>
  );
}
