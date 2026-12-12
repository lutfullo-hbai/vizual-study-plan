import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { fetchLessonDetail, serverApiBaseUrl } from "./lesson";

describe("serverApiBaseUrl", () => {
  const saved = { ...process.env };

  beforeEach(() => {
    delete process.env.API_INTERNAL_URL;
    delete process.env.NEXT_PUBLIC_API_URL;
  });

  afterEach(() => {
    process.env = { ...saved };
  });

  it("prefers the internal URL over the public one", () => {
    process.env.NEXT_PUBLIC_API_URL = "http://localhost:8000/api/v1";
    process.env.API_INTERNAL_URL = "http://api:8000/api/v1/";

    expect(serverApiBaseUrl()).toBe("http://api:8000/api/v1");
  });

  it("falls back to the public URL", () => {
    process.env.NEXT_PUBLIC_API_URL = "http://localhost:8000/api/v1";

    expect(serverApiBaseUrl()).toBe("http://localhost:8000/api/v1");
  });
});

describe("fetchLessonDetail", () => {
  const fetchMock = vi.fn();

  beforeEach(() => {
    fetchMock.mockReset();
    vi.stubGlobal("fetch", fetchMock);
    process.env.API_INTERNAL_URL = "http://api:8000/api/v1";
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    delete process.env.API_INTERNAL_URL;
  });

  it("returns null on non-OK responses", async () => {
    fetchMock.mockResolvedValue(new Response("{}", { status: 404 }));

    await expect(
      fetchLessonDetail("ai-basics", "intro", "missing", "ru"),
    ).resolves.toBeNull();
    const [url] = fetchMock.mock.calls[0] as [string];
    expect(url).toBe(
      "http://api:8000/api/v1/tracks/ai-basics/modules/intro/lessons/missing?locale=ru",
    );
  });

  it("returns the lesson on success", async () => {
    fetchMock.mockResolvedValue(
      new Response(
        JSON.stringify({
          slug: "first-lesson",
          title: "Birinchi dars",
          body_mdx: "Matn",
        }),
        { status: 200, headers: { "Content-Type": "application/json" } },
      ),
    );

    const lesson = await fetchLessonDetail(
      "ai-basics",
      "intro",
      "first-lesson",
      "uz",
    );

    expect(lesson?.title).toBe("Birinchi dars");
  });
});
