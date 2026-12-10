import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { clearAccessToken, setAccessToken } from "./client";
import { getQuiz, submitQuizAttempt } from "./quiz";

describe("quiz api", () => {
  const fetchMock = vi.fn();

  beforeEach(() => {
    fetchMock.mockReset();
    vi.stubGlobal("fetch", fetchMock);
    clearAccessToken();
    process.env.NEXT_PUBLIC_API_URL = "http://localhost:8000/api/v1";
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    delete process.env.NEXT_PUBLIC_API_URL;
  });

  it("fetches quiz questions without exposing scoring", async () => {
    fetchMock.mockResolvedValue(
      new Response(
        JSON.stringify({
          id: "quiz-1",
          lesson_slug: "first-lesson",
          pass_score: 70,
          questions: [],
        }),
        { status: 200, headers: { "Content-Type": "application/json" } },
      ),
    );

    const quiz = await getQuiz("ai-basics", "intro", "first-lesson");

    expect(quiz.pass_score).toBe(70);
    const [url, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(url).toBe(
      "http://localhost:8000/api/v1/tracks/ai-basics/intro/lessons/first-lesson/quiz".replace(
        "/intro/",
        "/modules/intro/",
      ),
    );
    expect(init.method).toBeUndefined();
  });

  it("submits answers with the stored access token", async () => {
    setAccessToken("token-1");
    fetchMock.mockResolvedValue(
      new Response(JSON.stringify({ id: "attempt-1", score: 100 }), {
        status: 201,
        headers: { "Content-Type": "application/json" },
      }),
    );

    await submitQuizAttempt("quiz-1", { q1: "o1", q2: ["o2"] });

    const [url, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(url).toBe("http://localhost:8000/api/v1/quizzes/quiz-1/attempts");
    expect(init.method).toBe("POST");
    expect(new Headers(init.headers).get("Authorization")).toBe(
      "Bearer token-1",
    );
    expect(init.body).toBe(
      JSON.stringify({ answers: { q1: "o1", q2: ["o2"] } }),
    );
  });
});
