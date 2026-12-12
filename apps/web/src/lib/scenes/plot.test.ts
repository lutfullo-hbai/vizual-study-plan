import { describe, expect, it } from "vitest";
import {
  descentStep,
  parabolaPoints,
  parabolaY,
  plotPoint,
  toPlotSvgX,
} from "./plot";

describe("parabola", () => {
  it("is zero at its minimum", () => {
    expect(parabolaY(2, 2)).toBe(0);
    expect(parabolaY(2, 5)).toBe(9);
  });

  it("samples points across the domain with the minimum at the vertex", () => {
    const points = parabolaPoints(1);

    expect(points).toHaveLength(41);
    expect(points[0].x).toBe(-5);
    expect(points.at(-1)?.x).toBe(5);
    const lowest = points.reduce((acc, point) =>
      point.y < acc.y ? point : acc,
    );
    expect(lowest.x).toBeCloseTo(1);
    expect(lowest.y).toBeCloseTo(0);
  });

  it("maps data coordinates into the plot area", () => {
    expect(toPlotSvgX(-5)).toBe(50);
    expect(toPlotSvgX(5)).toBe(550);
    expect(toPlotSvgX(0)).toBe(300);
    expect(plotPoint(1, 1).svgY).toBeGreaterThan(plotPoint(1, 4).svgY);
  });
});

describe("descentStep", () => {
  it("moves halfway toward the minimum by default", () => {
    expect(descentStep(-4, 1)).toBe(-1.5);
    expect(descentStep(-1.5, 1)).toBe(-0.25);
  });

  it("respects a custom rate", () => {
    expect(descentStep(3, 1, 0.25)).toBe(2.5);
  });
});
