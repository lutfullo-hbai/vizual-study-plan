"use client";

import { useTranslations } from "next-intl";
import { useUserStreak } from "@/hooks/use-streaks";

export function StreakChip() {
  const t = useTranslations("Progress");
  const { data: streak } = useUserStreak();

  if (!streak || streak.current === 0) {
    return null;
  }

  return (
    <span
      className="streak-chip"
      title={t("streakDays", { count: streak.current })}
    >
      <svg
        viewBox="0 0 24 24"
        width="16"
        height="16"
        aria-hidden="true"
        focusable="false"
      >
        <path
          fill="currentColor"
          d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"
        />
      </svg>
      <span>{streak.current}</span>
    </span>
  );
}
