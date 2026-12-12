"use client";

import type { SceneDocument } from "@/lib/scenes/types";
import { parseTable } from "@/lib/scenes/table";
import { codeLineIndex } from "@/lib/scenes/code";
import type { ActorStates } from "@/lib/scenes/player";

export function TableView({
  scene,
  states,
  hideValue = false,
}: {
  scene: SceneDocument;
  states: ActorStates;
  hideValue?: boolean;
}) {
  const visibleTableActors = scene.actors.filter(
    (actor) => actor.type === "table" && states[actor.id]?.visible,
  );
  if (visibleTableActors.length === 0) {
    return null;
  }

  return (
    <>
      {visibleTableActors.map((actor) => {
        const table = parseTable(actor.label);
        const activeRow = hideValue
          ? null
          : codeLineIndex(states[actor.id]?.value);
        return (
          <table key={actor.id} className="scene-table">
            <caption>{table.title}</caption>
            <thead>
              <tr>
                {table.headers.map((header, index) => (
                  <th key={index} scope="col">
                    {header}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {table.rows.map((row, rowIndex) => (
                <tr
                  key={rowIndex}
                  className={rowIndex === activeRow ? "active" : undefined}
                >
                  {row.map((cell, cellIndex) => (
                    <td key={cellIndex}>{cell}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        );
      })}
    </>
  );
}
