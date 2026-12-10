"use client";

import { useEffect, useRef, useState, type FormEvent } from "react";
import { useTranslations } from "next-intl";
import { useUpdateLessonProgress, useUserProgress } from "@/hooks/use-progress";
import { ApiError } from "@/lib/api/client";
import { Button } from "@/components/ui/button";

export function FeynmanStep({
  trackSlug,
  moduleSlug,
  lessonSlug,
}: {
  trackSlug: string;
  moduleSlug: string;
  lessonSlug: string;
}) {
  const t = useTranslations("Progress");
  const { data, isError } = useUserProgress();
  const update = useUpdateLessonProgress();
  const [text, setText] = useState("");
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const initialized = useRef(false);

  const entry = data?.lessons.find(
    (lesson) =>
      lesson.track_slug === trackSlug &&
      lesson.module_slug === moduleSlug &&
      lesson.lesson_slug === lessonSlug,
  );

  useEffect(() => {
    if (data && !initialized.current) {
      initialized.current = true;
      setText(entry?.feynman_text ?? "");
    }
  }, [data, entry]);

  if (isError) {
    return null;
  }

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setSaved(false);
    try {
      await update.mutateAsync({
        trackSlug,
        moduleSlug,
        lessonSlug,
        feynmanText: text,
      });
      setSaved(true);
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.detail : t("genericError"));
    }
  }

  return (
    <section
      className="lesson-block feynman-step"
      aria-label={t("feynmanTitle")}
    >
      <h2>{t("feynmanTitle")}</h2>
      <p className="feynman-hint">{t("feynmanHint")}</p>
      <form className="feynman-form" onSubmit={onSubmit}>
        <label htmlFor="feynman-text">{t("feynmanTitle")}</label>
        <textarea
          id="feynman-text"
          className="feynman-textarea"
          value={text}
          placeholder={t("feynmanPlaceholder")}
          maxLength={500}
          rows={3}
          onChange={(event) => {
            setText(event.target.value);
            setSaved(false);
          }}
        />
        <div className="feynman-actions">
          <Button
            type="submit"
            disabled={update.isPending || text.trim() === ""}
          >
            {t("saveReflection")}
          </Button>
          <span className="feynman-counter" aria-live="polite">
            {saved ? t("saved") : `${text.length} / 500`}
          </span>
        </div>
        {error ? (
          <p className="form-error" role="alert">
            {error}
          </p>
        ) : null}
      </form>
    </section>
  );
}
