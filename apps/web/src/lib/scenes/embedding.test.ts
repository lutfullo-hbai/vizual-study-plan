import { describe, expect, it } from "vitest";
import { embeddingToSvg, parseEmbeddingPoint } from "./embedding";

describe("parseEmbeddingPoint", () => {
  it("parses coordinate pairs", () => {
    expect(parseEmbeddingPoint("0.8,-0.3")).toEqual({ x: 0.8, y: -0.3 });
    expect(parseEmbeddingPoint(" 1 , 0 ")).toEqual({ x: 1, y: 0 });
  });

  it("rejects non-coordinate values", () => {
    expect(parseEmbeddingPoint("x,y")).toBeNull();
    expect(parseEmbeddingPoint(5)).toBeNull();
    expect(parseEmbeddingPoint(undefined)).toBeNull();
    expect(parseEmbeddingPoint("1,2,3")).toBeNull();
  });
});

describe("embeddingToSvg", () => {
  it("maps the unit square into the viewport and clamps outside", () => {
    expect(embeddingToSvg({ x: -1, y: 1 }, 600, 300)).toEqual({
      svgX: 0,
      svgY: 0,
    });
    expect(embeddingToSvg({ x: 1, y: -1 }, 600, 300)).toEqual({
      svgX: 600,
      svgY: 300,
    });
    expect(embeddingToSvg({ x: 5, y: -5 }, 600, 300)).toEqual({
      svgX: 600,
      svgY: 300,
    });
  });
});
