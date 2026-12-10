"use client";

import { useTranslations } from "next-intl";
import { useUpdateLessonProgress, useUserProgress } from "@/hooks/use-progress";
import { ProgressRing } from "./progress-ring";
import { Mascot } from "@/components/mascot/mascot";
import { Button } from "@/components/ui/button";

export function LessonProgressSection({
  trackSlug,
  moduleSlug,
  lessonSlug,
}: {
  trackSlug: string;
  moduleSlug: string;
  lessonSlug: string;
}) {
  const t = useTranslations("Progress");
  const { data, isPending, isError } = useUserProgress();
  const update = useUpdateLessonProgress();

  if (isPending) {
    return (
      <section
        className="lesson-block progress-section"
        aria-label={t("overall")}
      >
        <p>{t("loading")}</p>
      </section>
    );
  }
  if (isError || !data) {
    return null;
  }

  const entry = data.lessons.find(
    (lesson) =>
      lesson.track_slug === trackSlug &&
      lesson.module_slug === moduleSlug &&
      lesson.lesson_slug === lessonSlug,
  );
  const status = entry?.status ?? "not_started";
  const statusLabel =
    status === "completed"
      ? t("completed")
      : status === "in_progress"
        ? t("inProgress")
        : t("notStarted");

  return (
    <section
      className="lesson-block progress-section"
      aria-label={t("overall")}
    >
      <ProgressRing
        percent={data.percent}
        label={t("overall")}
        complete={data.percent === 100}
      />
      <div className="progress-section-text">
        <p className="progress-status">{statusLabel}</p>
        <p className="progress-counts">
          {data.completed_count} / {data.total_count}
        </p>
        {status === "completed" ? <Mascot mood="happy" size={56} /> : null}
        {status !== "completed" ? (
          <Button
            disabled={update.isPending}
            onClick={() =>
              update.mutate({
                trackSlug,
                moduleSlug,
                lessonSlug,
                status: "completed",
              })
            }
          >
            {t("completeLesson")}
          </Button>
        ) : null}
      </div>
    </section>
  );
}
