"use client";

import { useTranslations } from "next-intl";
import { useAchievements } from "@/hooks/use-streaks";

export function AchievementsList() {
  const t = useTranslations("Progress");
  const { data, isPending, isError } = useAchievements();

  if (isPending) {
    return (
      <section aria-label={t("achievements")}>
        <h2>{t("achievements")}</h2>
        <p>{t("loading")}</p>
      </section>
    );
  }
  if (isError || !data) {
    return null;
  }

  return (
    <section aria-label={t("achievements")}>
      <h2>{t("achievements")}</h2>
      <div className="achievements-grid">
        {data.map((achievement) => {
          const earned = achievement.earned_at !== null;
          return (
            <div
              key={achievement.code}
              className={`achievement-badge${earned ? " earned" : ""}`}
              aria-label={
                earned
                  ? `${achievement.title} (${t("earned")})`
                  : achievement.title
              }
            >
              <span aria-hidden="true">{earned ? "✓" : "○"}</span>
              <span>{achievement.title}</span>
            </div>
          );
        })}
      </div>
    </section>
  );
}
