"use client";

import { useState } from "react";
import { useTranslations } from "next-intl";
import { useDueReviews, useGradeReview } from "@/hooks/use-reviews";
import type { ReviewCard } from "@/lib/api/reviews";
import { Button } from "@/components/ui/button";
import { Mascot } from "@/components/mascot/mascot";

const GRADES = [
  { quality: 0, labelKey: "again", variant: "ghost" },
  { quality: 2, labelKey: "hard", variant: "secondary" },
  { quality: 4, labelKey: "good", variant: "secondary" },
  { quality: 5, labelKey: "easy", variant: "primary" },
] as const;

function ReviewCardItem({ card }: { card: ReviewCard }) {
  const t = useTranslations("Reviews");
  const grade = useGradeReview();
  const [revealed, setRevealed] = useState(false);

  return (
    <article className="lesson-block review-card">
      <p className="review-prompt">{card.prompt}</p>
      {!revealed ? (
        <Button variant="secondary" onClick={() => setRevealed(true)}>
          {t("showAnswer")}
        </Button>
      ) : (
        <div className="review-answer">
          {card.correct_option_texts.length > 0 ? (
            <>
              <p className="review-answer-label">{t("answer")}</p>
              <ul>
                {card.correct_option_texts.map((text) => (
                  <li key={text}>{text}</li>
                ))}
              </ul>
            </>
          ) : null}
          <p>{card.explanation}</p>
          <div className="review-grades">
            {GRADES.map((item) => (
              <Button
                key={item.quality}
                variant={item.variant}
                disabled={grade.isPending}
                onClick={() =>
                  grade.mutate({
                    questionId: card.question_id,
                    quality: item.quality,
                  })
                }
              >
                {t(item.labelKey)}
              </Button>
            ))}
          </div>
        </div>
      )}
    </article>
  );
}

export function ReviewSession() {
  const t = useTranslations("Reviews");
  const { data: cards, isPending, isError } = useDueReviews();

  if (isPending) {
    return <p>{t("loading")}</p>;
  }
  if (isError) {
    return <p role="alert">{t("loadError")}</p>;
  }
  if (!cards || cards.length === 0) {
    return (
      <div className="review-empty">
        <Mascot mood="happy" size={84} />
        <p className="review-done">{t("allDone")}</p>
      </div>
    );
  }

  return (
    <div className="review-list">
      {cards.map((card) => (
        <ReviewCardItem key={card.id} card={card} />
      ))}
    </div>
  );
}
