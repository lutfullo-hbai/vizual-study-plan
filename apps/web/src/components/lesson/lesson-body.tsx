"use client";

import { useMemo, type ReactNode } from "react";
import { MDXRemote, type MDXRemoteSerializeResult } from "next-mdx-remote";
import { useTranslations } from "next-intl";
import { ScenePlayer } from "@/components/scenes/scene-player";
import { GlossaryTip } from "@/components/glossary/glossary-tip";
import { PracticeRunner } from "@/components/practice/practice-runner";
import type { PracticeTaskDetail } from "@/lib/api/practice";
import { parseScene } from "@/lib/scenes/validate";
import type { SceneDocument } from "@/lib/scenes/types";

function Block({
  className,
  children,
}: {
  className: string;
  children?: ReactNode;
}) {
  return <section className={`lesson-block ${className}`}>{children}</section>;
}

export function LessonBody({
  serialized,
  scene,
  practice = null,
}: {
  serialized: MDXRemoteSerializeResult;
  scene: unknown;
  practice?: PracticeTaskDetail | null;
}) {
  const t = useTranslations("Lesson");

  const parsedScene = useMemo<SceneDocument | null>(() => {
    try {
      return parseScene(scene);
    } catch {
      return null;
    }
  }, [scene]);

  const components = {
    Hook: ({ children }: { children?: ReactNode }) => (
      <Block className="lesson-hook">{children}</Block>
    ),
    Scene: ({ id }: { id?: string }) =>
      parsedScene && id === parsedScene.id ? (
        <ScenePlayer scene={parsedScene} />
      ) : (
        <p className="scene-missing">{t("sceneUnavailable")}</p>
      ),
    Practice: ({ children }: { children?: ReactNode }) => (
      <Block className="lesson-practice">
        <h2>{t("practice")}</h2>
        {practice ? (
          <PracticeRunner
            starterCode={practice.starter_code}
            taskId={practice.id}
            tests={practice.tests}
          />
        ) : (
          (children ?? <p>{t("practiceSoon")}</p>)
        )}
      </Block>
    ),
    Recall: ({ children }: { children?: ReactNode }) => (
      <Block className="lesson-recall">
        <h2>{t("recall")}</h2>
        {children}
      </Block>
    ),
    GlossaryTip: ({
      term,
      children,
    }: {
      term: string;
      children?: ReactNode;
    }) => <GlossaryTip term={term}>{children}</GlossaryTip>,
  };

  return (
    <div className="lesson-body">
      <MDXRemote {...serialized} components={components} />
    </div>
  );
}
