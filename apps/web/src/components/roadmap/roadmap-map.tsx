"use client";

import { useLocale, useTranslations } from "next-intl";
import { useRoadmap } from "@/hooks/use-roadmap";
import { useUserProgress } from "@/hooks/use-progress";
import { buildRoadmapTree } from "@/lib/roadmap";
import { Link } from "@/i18n/navigation";

export function RoadmapMap() {
  const locale = useLocale();
  const t = useTranslations("Roadmap");
  const { data: graph, isPending, isError } = useRoadmap(locale);
  const { data: progress } = useUserProgress();

  if (isPending) {
    return <p>{t("loading")}</p>;
  }
  if (isError || !graph) {
    return <p role="alert">{t("loadError")}</p>;
  }

  const statusByLesson = new Map(
    (progress?.lessons ?? []).map((lesson) => [
      lesson.lesson_slug,
      lesson.status,
    ]),
  );

  return (
    <div className="roadmap-lanes">
      {buildRoadmapTree(graph).map((track) => (
        <section
          key={track.slug}
          className="roadmap-lane"
          aria-label={track.title}
        >
          <h2>{track.title}</h2>
          {track.modules.map((module) => (
            <div key={module.slug} className="roadmap-module">
              <h3>{module.title}</h3>
              <ul className="roadmap-lessons">
                {module.lessons.map((lesson) => {
                  const status =
                    statusByLesson.get(lesson.slug) ?? "not_started";
                  return (
                    <li key={lesson.slug}>
                      <Link
                        href={`/tracks/${track.slug}/modules/${module.slug}/lessons/${lesson.slug}`}
                        className={`roadmap-lesson status-${status}`}
                      >
                        <span
                          className="roadmap-lesson-dot"
                          aria-hidden="true"
                        />
                        <span>
                          {lesson.title}
                          {lesson.prerequisites.length > 0 ? (
                            <span className="roadmap-prereq">
                              {t("prerequisite", {
                                title: lesson.prerequisites[0],
                              })}
                            </span>
                          ) : null}
                        </span>
                      </Link>
                    </li>
                  );
                })}
              </ul>
            </div>
          ))}
        </section>
      ))}
    </div>
  );
}
