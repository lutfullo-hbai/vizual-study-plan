"use client";

import { useState, type FormEvent } from "react";
import { useTranslations } from "next-intl";
import { useQuiz } from "@/hooks/use-quiz";
import {
  submitQuizAttempt,
  type QuizAnswers,
  type QuizAttemptOut,
  type QuizQuestion,
} from "@/lib/api/quiz";
import { ApiError } from "@/lib/api/client";
import { Button } from "@/components/ui/button";

type AnswerValue = string | string[];

function isAnswered(value: AnswerValue | undefined): boolean {
  if (value === undefined) {
    return false;
  }
  return Array.isArray(value) ? value.length > 0 : value.trim() !== "";
}

function QuestionField({
  question,
  value,
  disabled,
  onChange,
}: {
  question: QuizQuestion;
  value: AnswerValue | undefined;
  disabled: boolean;
  onChange: (value: AnswerValue) => void;
}) {
  if (question.type === "short_text") {
    return (
      <input
        className="quiz-text-input"
        type="text"
        aria-label={question.prompt}
        value={typeof value === "string" ? value : ""}
        disabled={disabled}
        onChange={(event) => onChange(event.target.value)}
      />
    );
  }

  return (
    <>
      {question.options.map((option) => {
        const selected = Array.isArray(value)
          ? value.includes(option.id)
          : value === option.id;
        return (
          <label key={option.id} className="quiz-option">
            <input
              type={question.type === "multiple" ? "checkbox" : "radio"}
              name={question.id}
              checked={selected}
              disabled={disabled}
              onChange={() => {
                if (question.type === "multiple") {
                  const current = Array.isArray(value) ? value : [];
                  onChange(
                    current.includes(option.id)
                      ? current.filter((item) => item !== option.id)
                      : [...current, option.id],
                  );
                } else {
                  onChange(option.id);
                }
              }}
            />
            {option.text}
          </label>
        );
      })}
    </>
  );
}

export function QuizSection({
  trackSlug,
  moduleSlug,
  lessonSlug,
}: {
  trackSlug: string;
  moduleSlug: string;
  lessonSlug: string;
}) {
  const t = useTranslations("Quiz");
  const {
    data: quiz,
    isPending,
    isError,
  } = useQuiz(trackSlug, moduleSlug, lessonSlug);
  const [answers, setAnswers] = useState<QuizAnswers>({});
  const [result, setResult] = useState<QuizAttemptOut | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!quiz) {
      return;
    }
    setError(null);
    setSubmitting(true);
    try {
      setResult(await submitQuizAttempt(quiz.id, answers));
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.detail : t("genericError"));
    } finally {
      setSubmitting(false);
    }
  }

  function reset() {
    setAnswers({});
    setResult(null);
    setError(null);
  }

  const allAnswered =
    quiz?.questions.every((question) => isAnswered(answers[question.id])) ??
    false;
  const resultByQuestion = new Map(
    (result?.results ?? []).map((item) => [item.question_id, item]),
  );

  return (
    <section className="lesson-block quiz-section" aria-label={t("title")}>
      <h2>{t("title")}</h2>
      {isPending ? <p>{t("loading")}</p> : null}
      {isError ? <p role="alert">{t("loadError")}</p> : null}
      {quiz ? (
        <form onSubmit={onSubmit}>
          <p className="quiz-pass-score">
            {t("passScore", { score: quiz.pass_score })}
          </p>
          <ol className="quiz-questions">
            {quiz.questions.map((question) => {
              const item = resultByQuestion.get(question.id);
              return (
                <li key={question.id}>
                  <fieldset
                    className="quiz-question"
                    disabled={result !== null}
                  >
                    <legend>{question.prompt}</legend>
                    <QuestionField
                      question={question}
                      value={answers[question.id]}
                      disabled={result !== null}
                      onChange={(value) =>
                        setAnswers((current) => ({
                          ...current,
                          [question.id]: value,
                        }))
                      }
                    />
                    {item ? (
                      <p
                        className={`quiz-feedback ${item.correct ? "correct" : "incorrect"}`}
                        aria-live="polite"
                      >
                        {item.correct ? t("correct") : t("incorrect")}:{" "}
                        {item.explanation}
                      </p>
                    ) : null}
                  </fieldset>
                </li>
              );
            })}
          </ol>
          {error ? (
            <p className="form-error" role="alert">
              {error}
            </p>
          ) : null}
          {result ? (
            <>
              <p className="quiz-result" role="status">
                {t("score", {
                  score: result.score,
                  correct: result.correct_count,
                  total: result.total_count,
                })}{" "}
                {result.passed ? t("passed") : t("failed")}
              </p>
              <Button type="button" variant="ghost" onClick={reset}>
                {t("retry")}
              </Button>
            </>
          ) : (
            <Button type="submit" disabled={!allAnswered || submitting}>
              {submitting ? t("submitting") : t("submit")}
            </Button>
          )}
        </form>
      ) : null}
    </section>
  );
}
