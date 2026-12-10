import type { SceneValue } from "./types";

/** Active line index encoded in an actor value (numbers or numeric strings). */
export function codeLineIndex(value: SceneValue | undefined): number | null {
  const numeric =
    typeof value === "number"
      ? value
      : typeof value === "string" && value.trim() !== ""
        ? Number(value)
        : NaN;
  if (!Number.isFinite(numeric)) {
    return null;
  }
  return Math.max(0, Math.floor(numeric));
}

export function codeLines(source: string): string[] {
  return source.split("\n");
}
