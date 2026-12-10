import { describe, expect, it } from "vitest";
import { buildCheckSnippet, parseCheckOutput } from "./checker";

const TESTS = [
  { name: "yosh 12 ga teng", code: "assert yosh == 12" },
  { name: "salom chiqadi", code: "assert True" },
];

describe("buildCheckSnippet", () => {
  it("runs learner code before exec-wrapped tests", () => {
    const snippet = buildCheckSnippet("yosh = 12", TESTS);

    expect(snippet.startsWith("yosh = 12")).toBe(true);
    expect(snippet).toContain('exec("assert yosh == 12")');
    expect(snippet).toContain('print("PASS::" + "yosh 12 ga teng")');
    expect(snippet).toContain('print("FAIL::" + "salom chiqadi")');
  });
});

describe("parseCheckOutput", () => {
  it("parses PASS and FAIL markers", () => {
    expect(parseCheckOutput("hello\nPASS::a\nFAIL::b\n")).toEqual({
      a: true,
      b: false,
    });
  });

  it("returns empty results without markers", () => {
    expect(parseCheckOutput("hello\n")).toEqual({});
  });
});
