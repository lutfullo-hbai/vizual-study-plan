import { getTranslations, setRequestLocale } from "next-intl/server";
import { serialize } from "next-mdx-remote/serialize";
import { fetchLessonDetail, fetchPracticeTask } from "@/lib/api/lesson";
import { LessonBody } from "@/components/lesson/lesson-body";
import { QuizSection } from "@/components/quiz/quiz-section";
import { LessonProgressSection } from "@/components/progress/lesson-progress-section";
import { FeynmanStep } from "@/components/progress/feynman-step";
import { TutorPanel } from "@/components/tutor/tutor-panel";

export default async function LessonPage({
  params,
}: {
  params: Promise<{
    locale: string;
    trackSlug: string;
    moduleSlug: string;
    lessonSlug: string;
  }>;
}) {
  const { locale, trackSlug, moduleSlug, lessonSlug } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("Lesson");

  const lesson = await fetchLessonDetail(
    trackSlug,
    moduleSlug,
    lessonSlug,
    locale,
  );
  const practice = lesson
    ? await fetchPracticeTask(trackSlug, moduleSlug, lessonSlug)
    : null;
  if (!lesson) {
    return (
      <main className="page" id="main-content">
        <div className="lesson-inner">
          <h1>{t("loadError")}</h1>
        </div>
      </main>
    );
  }

  let serialized;
  try {
    serialized = await serialize(lesson.body_mdx);
  } catch {
    return (
      <main className="page" id="main-content">
        <div className="lesson-inner">
          <h1>{t("loadError")}</h1>
        </div>
      </main>
    );
  }

  return (
    <main className="page lesson-page" id="main-content">
      <article className="lesson-inner">
        <p className="eyebrow">{lesson.module_slug}</p>
        <h1>{lesson.title}</h1>
        <p className="lesson-meta">
          {t("minutes", { count: lesson.estimated_minutes })}
        </p>
        <LessonBody
          serialized={serialized}
          scene={lesson.scene ?? null}
          practice={practice}
        />
        <QuizSection
          trackSlug={trackSlug}
          moduleSlug={moduleSlug}
          lessonSlug={lessonSlug}
        />
        <LessonProgressSection
          trackSlug={trackSlug}
          moduleSlug={moduleSlug}
          lessonSlug={lessonSlug}
        />
        <FeynmanStep
          trackSlug={trackSlug}
          moduleSlug={moduleSlug}
          lessonSlug={lessonSlug}
        />
        <TutorPanel
          trackSlug={trackSlug}
          moduleSlug={moduleSlug}
          lessonSlug={lessonSlug}
        />
      </article>
    </main>
  );
}
