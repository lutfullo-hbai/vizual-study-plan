"use client";

import type { SceneDocument } from "@/lib/scenes/types";
import { codeLineIndex, codeLines } from "@/lib/scenes/code";
import type { ActorStates } from "@/lib/scenes/player";

export function CodeView({
  scene,
  states,
  hideValue = false,
}: {
  scene: SceneDocument;
  states: ActorStates;
  hideValue?: boolean;
}) {
  const visibleCodeActors = scene.actors.filter(
    (actor) => actor.type === "code" && states[actor.id]?.visible,
  );
  if (visibleCodeActors.length === 0) {
    return null;
  }

  return (
    <>
      {visibleCodeActors.map((actor) => {
        const activeIndex = hideValue
          ? null
          : codeLineIndex(states[actor.id]?.value);
        return (
          <pre key={actor.id} className="code-view" aria-label={actor.label}>
            {codeLines(actor.label).map((line, index) => (
              <span
                key={index}
                className={`code-line${index === activeIndex ? " active" : ""}`}
              >
                <span className="code-line-number">{index + 1}</span>
                {line || " "}
              </span>
            ))}
          </pre>
        );
      })}
    </>
  );
}
