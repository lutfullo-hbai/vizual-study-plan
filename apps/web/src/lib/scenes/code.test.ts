import { describe, expect, it } from "vitest";
import { codeLineIndex, codeLines } from "./code";

describe("codeLineIndex", () => {
  it("accepts numeric values and floors them", () => {
    expect(codeLineIndex(2)).toBe(2);
    expect(codeLineIndex("3")).toBe(3);
    expect(codeLineIndex(1.9)).toBe(1);
  });

  it("rejects non-numeric values and clamps negatives", () => {
    expect(codeLineIndex("x")).toBeNull();
    expect(codeLineIndex(undefined)).toBeNull();
    expect(codeLineIndex(null)).toBeNull();
    expect(codeLineIndex(-2)).toBe(0);
  });
});

describe("codeLines", () => {
  it("splits source into lines", () => {
    expect(codeLines("x = 2\ny = 3")).toEqual(["x = 2", "y = 3"]);
  });
});
