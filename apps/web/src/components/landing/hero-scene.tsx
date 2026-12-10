"use client";

import { useState } from "react";
import { useTranslations } from "next-intl";
import { Button } from "@/components/ui/button";

type Stage = "empty" | "filled" | "revealed";

export function HeroScene() {
  const t = useTranslations("Hero");
  const [stage, setStage] = useState<Stage>("empty");
  const [wrong, setWrong] = useState(false);

  function reset() {
    setStage("empty");
    setWrong(false);
  }

  return (
    <section className="hero-scene" aria-label={t("sceneTitle")}>
      <h2 className="scene-title">{t("sceneTitle")}</h2>
      <div
        className={`scene-box${stage === "empty" ? "" : " filled"}`}
        aria-live="polite"
      >
        <span className="scene-box-label">
          {stage === "empty" ? t("boxEmpty") : "yosh = 12"}
        </span>
      </div>

      {stage === "empty" ? (
        <Button onClick={() => setStage("filled")}>{t("putValue")}</Button>
      ) : null}

      {stage === "filled" ? (
        <>
          <p className="scene-question">{t("question")}</p>
          <div className="scene-options">
            <Button variant="secondary" onClick={() => setStage("revealed")}>
              12
            </Button>
            <Button variant="secondary" onClick={() => setWrong(true)}>
              {t("wrongOption")}
            </Button>
          </div>
          <p className="scene-feedback" aria-live="polite">
            {wrong ? t("tryAgain") : ""}
          </p>
        </>
      ) : null}

      {stage === "revealed" ? (
        <>
          <p className="scene-feedback" aria-live="polite">
            {t("success")}
          </p>
          <Button variant="ghost" onClick={reset}>
            {t("reset")}
          </Button>
        </>
      ) : null}
    </section>
  );
}
