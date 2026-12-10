import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { fetchGlossaryTerm, glossaryTermQueryKey } from "./glossary";

describe("glossary api", () => {
  const fetchMock = vi.fn();

  beforeEach(() => {
    fetchMock.mockReset();
    vi.stubGlobal("fetch", fetchMock);
    process.env.NEXT_PUBLIC_API_URL = "http://localhost:8000/api/v1";
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    delete process.env.NEXT_PUBLIC_API_URL;
  });

  it("requests the term for the locale", async () => {
    fetchMock.mockResolvedValue(
      new Response(
        JSON.stringify({
          slug: "ozgaruvchi",
          locale: "en",
          term: "Variable",
          kid_definition: "A named box",
          formal_definition: "A named location that stores a value",
        }),
        { status: 200, headers: { "Content-Type": "application/json" } },
      ),
    );

    const result = await fetchGlossaryTerm("ozgaruvchi", "en");

    expect(result.kid_definition).toBe("A named box");
    expect(fetchMock).toHaveBeenCalledWith(
      "http://localhost:8000/api/v1/glossary/ozgaruvchi?locale=en",
      expect.objectContaining({ credentials: "include" }),
    );
  });

  it("builds stable query keys", () => {
    expect(glossaryTermQueryKey("ozgaruvchi", "ru")).toEqual([
      "glossary-term",
      "ozgaruvchi",
      "ru",
    ]);
  });
});
