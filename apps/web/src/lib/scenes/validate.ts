import { MAX_SCENE_STEPS, type SceneDocument } from "./types";

const SLUG_PATTERN = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const ACTION_TYPES = new Set(["show", "hide", "set", "keep"]);

export class SceneValidationError extends Error {
  readonly issues: string[];

  constructor(issues: string[]) {
    super(`Invalid scene document: ${issues.join("; ")}`);
    this.name = "SceneValidationError";
    this.issues = issues;
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function checkKeys(
  record: Record<string, unknown>,
  allowed: readonly string[],
  path: string,
  issues: string[],
): void {
  for (const key of Object.keys(record)) {
    if (!allowed.includes(key)) {
      issues.push(`${path}: unknown property "${key}"`);
    }
  }
}

function isSlug(value: unknown): value is string {
  return typeof value === "string" && SLUG_PATTERN.test(value);
}

function isNonEmptyString(value: unknown): value is string {
  return typeof value === "string" && value.length > 0;
}

function isSceneValue(value: unknown): boolean {
  return (
    value === null ||
    typeof value === "string" ||
    typeof value === "boolean" ||
    (typeof value === "number" && Number.isFinite(value))
  );
}

function validateActor(
  value: unknown,
  index: number,
  issues: string[],
  ids: Set<string>,
  parents: { index: number; parent: string }[],
): void {
  const path = `actors[${index}]`;
  if (!isRecord(value)) {
    issues.push(`${path}: must be an object`);
    return;
  }
  checkKeys(value, ["id", "type", "label", "parent"], path, issues);
  if (!isSlug(value.id)) {
    issues.push(`${path}.id: must be a slug`);
  } else if (ids.has(value.id)) {
    issues.push(`${path}.id: duplicate actor id "${value.id}"`);
  } else {
    ids.add(value.id);
  }
  if (!isSlug(value.type)) {
    issues.push(`${path}.type: must be a slug`);
  }
  if (!isNonEmptyString(value.label)) {
    issues.push(`${path}.label: must be a non-empty string`);
  }
  if (value.parent !== undefined) {
    if (!isSlug(value.parent)) {
      issues.push(`${path}.parent: must be a slug`);
    } else {
      parents.push({ index, parent: value.parent });
    }
  }
}

function validateAction(
  value: unknown,
  path: string,
  actorIds: Set<string>,
  issues: string[],
): void {
  if (!isRecord(value)) {
    issues.push(`${path}: must be an object`);
    return;
  }
  const type = value.type;
  if (typeof type !== "string" || !ACTION_TYPES.has(type)) {
    issues.push(`${path}.type: unsupported action type`);
    return;
  }
  checkKeys(
    value,
    type === "set" ? ["type", "actor", "value"] : ["type", "actor"],
    path,
    issues,
  );
  if (!isSlug(value.actor)) {
    issues.push(`${path}.actor: must be a slug`);
  } else if (!actorIds.has(value.actor)) {
    issues.push(`${path}.actor: unknown actor "${value.actor}"`);
  }
  if (type === "set" && !isSceneValue(value.value)) {
    issues.push(`${path}.value: must be a string, number, boolean or null`);
  }
}

function validateStep(
  value: unknown,
  index: number,
  actorIds: Set<string>,
  issues: string[],
): void {
  const path = `steps[${index}]`;
  if (!isRecord(value)) {
    issues.push(`${path}: must be an object`);
    return;
  }
  checkKeys(value, ["caption", "do"], path, issues);
  if (!isNonEmptyString(value.caption)) {
    issues.push(`${path}.caption: must be a non-empty string`);
  }
  if (!Array.isArray(value.do) || value.do.length !== 1) {
    issues.push(`${path}.do: must contain exactly one action`);
    return;
  }
  validateAction(value.do[0], `${path}.do[0]`, actorIds, issues);
}

function validateControl(
  value: unknown,
  index: number,
  issues: string[],
): boolean {
  const path = `controls[${index}]`;
  if (!isRecord(value)) {
    issues.push(`${path}: must be an object`);
    return false;
  }
  if (value.type === "predict") {
    checkKeys(value, ["type", "question", "options", "answer"], path, issues);
    if (!isNonEmptyString(value.question)) {
      issues.push(`${path}.question: must be a non-empty string`);
    }
    if (value.options !== undefined) {
      const options = value.options;
      if (
        !Array.isArray(options) ||
        options.length < 2 ||
        !options.every(isNonEmptyString) ||
        new Set(options).size !== options.length
      ) {
        issues.push(
          `${path}.options: must contain at least two unique non-empty strings`,
        );
      } else if (
        value.answer !== undefined &&
        (typeof value.answer !== "string" || !options.includes(value.answer))
      ) {
        issues.push(`${path}.answer: must be one of the options`);
      }
    } else if (value.answer !== undefined && !isNonEmptyString(value.answer)) {
      issues.push(`${path}.answer: must be a non-empty string`);
    }
    return true;
  }
  if (value.type === "slider") {
    checkKeys(
      value,
      ["type", "label", "min", "max", "step", "default", "unit"],
      path,
      issues,
    );
    if (!isNonEmptyString(value.label)) {
      issues.push(`${path}.label: must be a non-empty string`);
    }
    const minOk = typeof value.min === "number" && Number.isFinite(value.min);
    const maxOk = typeof value.max === "number" && Number.isFinite(value.max);
    if (!minOk) {
      issues.push(`${path}.min: must be a finite number`);
    }
    if (!maxOk) {
      issues.push(`${path}.max: must be a finite number`);
    }
    if (
      minOk &&
      maxOk &&
      typeof value.min === "number" &&
      typeof value.max === "number"
    ) {
      if (value.min >= value.max) {
        issues.push(`${path}: min must be less than max`);
      }
    }
    if (
      value.step !== undefined &&
      (typeof value.step !== "number" ||
        !Number.isFinite(value.step) ||
        value.step <= 0)
    ) {
      issues.push(`${path}.step: must be a positive number`);
    }
    if (value.default !== undefined) {
      if (
        typeof value.default !== "number" ||
        !Number.isFinite(value.default)
      ) {
        issues.push(`${path}.default: must be a finite number`);
      } else if (
        minOk &&
        maxOk &&
        typeof value.min === "number" &&
        typeof value.max === "number" &&
        (value.default < value.min || value.default > value.max)
      ) {
        issues.push(`${path}.default: must be between min and max`);
      }
    }
    if (value.unit !== undefined && !isNonEmptyString(value.unit)) {
      issues.push(`${path}.unit: must be a non-empty string`);
    }
    return false;
  }
  issues.push(`${path}.type: unsupported control type`);
  return false;
}

/** Returns validation issues for a scene document value (empty array = valid). */
export function validateScene(value: unknown): string[] {
  const issues: string[] = [];
  if (!isRecord(value)) {
    return ["scene: must be an object"];
  }
  checkKeys(
    value,
    ["id", "actors", "steps", "controls", "edges"],
    "scene",
    issues,
  );
  if (!isSlug(value.id)) {
    issues.push("id: must be a slug");
  }

  const actorIds = new Set<string>();
  const actorParents: { index: number; parent: string }[] = [];
  if (!Array.isArray(value.actors) || value.actors.length === 0) {
    issues.push("actors: must be a non-empty array");
  } else {
    value.actors.forEach((actor, index) =>
      validateActor(actor, index, issues, actorIds, actorParents),
    );
    for (const { index, parent } of actorParents) {
      if (!actorIds.has(parent)) {
        issues.push(`actors[${index}].parent: unknown actor "${parent}"`);
      }
    }
    const parentById = new Map<string, string>();
    value.actors.forEach((actor) => {
      if (
        isRecord(actor) &&
        typeof actor.id === "string" &&
        typeof actor.parent === "string"
      ) {
        parentById.set(actor.id, actor.parent);
      }
    });
    for (const actorId of parentById.keys()) {
      const seen = new Set<string>();
      let current: string | undefined = actorId;
      let cycle = false;
      while (current !== undefined) {
        if (seen.has(current)) {
          cycle = true;
          break;
        }
        seen.add(current);
        current = parentById.get(current);
      }
      if (cycle) {
        issues.push(`actors: parent cycle detected at "${actorId}"`);
        break;
      }
    }
  }

  if (value.edges !== undefined) {
    if (!Array.isArray(value.edges)) {
      issues.push("edges: must be an array");
    } else {
      const seenEdges = new Set<string>();
      value.edges.forEach((edge, index) => {
        const path = `edges[${index}]`;
        if (!isRecord(edge)) {
          issues.push(`${path}: must be an object`);
          return;
        }
        checkKeys(edge, ["from", "to"], path, issues);
        const fromOk = isSlug(edge.from);
        const toOk = isSlug(edge.to);
        if (!fromOk) {
          issues.push(`${path}.from: must be a slug`);
        } else if (!actorIds.has(edge.from as string)) {
          issues.push(`${path}.from: unknown actor "${String(edge.from)}"`);
        }
        if (!toOk) {
          issues.push(`${path}.to: must be a slug`);
        } else if (!actorIds.has(edge.to as string)) {
          issues.push(`${path}.to: unknown actor "${String(edge.to)}"`);
        }
        if (fromOk && toOk) {
          const key = `${edge.from as string}->${edge.to as string}`;
          if (seenEdges.has(key)) {
            issues.push(`${path}: duplicate edge "${key}"`);
          }
          seenEdges.add(key);
        }
      });
    }
  }

  if (!Array.isArray(value.steps) || value.steps.length === 0) {
    issues.push("steps: must be a non-empty array");
  } else {
    if (value.steps.length > MAX_SCENE_STEPS) {
      issues.push(`steps: at most ${MAX_SCENE_STEPS} steps are allowed`);
    }
    value.steps.forEach((step, index) =>
      validateStep(step, index, actorIds, issues),
    );
  }

  if (!Array.isArray(value.controls) || value.controls.length === 0) {
    issues.push("controls: must be a non-empty array");
  } else {
    const hasPredict = value.controls.map((control, index) =>
      validateControl(control, index, issues),
    );
    if (!hasPredict.some(Boolean)) {
      issues.push("controls: at least one predict control is required");
    }
  }

  return issues;
}

export function parseScene(value: unknown): SceneDocument {
  const issues = validateScene(value);
  if (issues.length > 0) {
    throw new SceneValidationError(issues);
  }
  return value as SceneDocument;
}
