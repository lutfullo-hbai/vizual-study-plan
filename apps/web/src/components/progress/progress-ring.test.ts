import { describe, expect, it } from "vitest";
import { ringStrokeDashoffset } from "./progress-ring";

describe("ringStrokeDashoffset", () => {
  it("is full circumference at 0 percent and zero at 100", () => {
    expect(ringStrokeDashoffset(0, 42)).toBeCloseTo(2 * Math.PI * 42);
    expect(ringStrokeDashoffset(100, 42)).toBe(0);
    expect(ringStrokeDashoffset(50, 42)).toBeCloseTo(Math.PI * 42);
  });

  it("clamps out-of-range percents", () => {
    expect(ringStrokeDashoffset(-10, 42)).toBeCloseTo(2 * Math.PI * 42);
    expect(ringStrokeDashoffset(150, 42)).toBe(0);
  });
});
