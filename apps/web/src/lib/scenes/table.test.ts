import { describe, expect, it } from "vitest";
import { parseTable } from "./table";

describe("parseTable", () => {
  it("parses title, headers and rows", () => {
    expect(parseTable("DataFrame\nIsm|Ball\nAli|90\nVali|75")).toEqual({
      title: "DataFrame",
      headers: ["Ism", "Ball"],
      rows: [
        ["Ali", "90"],
        ["Vali", "75"],
      ],
    });
  });

  it("pads ragged rows to the header width", () => {
    expect(parseTable("T\nA|B\nonly").rows).toEqual([["only", ""]]);
  });

  it("handles a title-only label", () => {
    expect(parseTable("Faqat sarlavha")).toEqual({
      title: "Faqat sarlavha",
      headers: [""],
      rows: [],
    });
  });
});
