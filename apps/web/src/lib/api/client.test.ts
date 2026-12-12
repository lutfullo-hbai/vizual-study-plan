import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import {
  ApiError,
  apiBaseUrl,
  clearAccessToken,
  fetchCurrentUser,
  getAccessToken,
  login,
  refreshSession,
} from "./client";

function jsonResponse(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

describe("api client", () => {
  const fetchMock = vi.fn();

  beforeEach(() => {
    fetchMock.mockReset();
    vi.stubGlobal("fetch", fetchMock);
    clearAccessToken();
    process.env.NEXT_PUBLIC_API_URL = "http://localhost:8000/api/v1/";
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    delete process.env.NEXT_PUBLIC_API_URL;
  });

  it("strips trailing slashes from the base URL", () => {
    expect(apiBaseUrl()).toBe("http://localhost:8000/api/v1");
  });

  it("logs in, stores the access token and sends credentials", async () => {
    fetchMock.mockResolvedValue(
      jsonResponse(200, {
        user: {
          id: "1",
          email: "a@example.com",
          display_name: "A",
          role: "user",
        },
        access_token: "access-123",
        token_type: "bearer",
      }),
    );

    const result = await login({
      email: "a@example.com",
      password: "secret-password",
    });

    expect(result.access_token).toBe("access-123");
    expect(getAccessToken()).toBe("access-123");
    const [url, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(url).toBe("http://localhost:8000/api/v1/auth/login");
    expect(init.method).toBe("POST");
    expect(init.credentials).toBe("include");
    expect(init.body).toBe(
      JSON.stringify({ email: "a@example.com", password: "secret-password" }),
    );
  });

  it("maps problem+json errors to ApiError", async () => {
    fetchMock.mockResolvedValue(
      jsonResponse(401, {
        title: "Unauthorized",
        detail: "Invalid credentials",
        code: "invalid_credentials",
      }),
    );

    await expect(
      login({ email: "a@example.com", password: "wrong" }),
    ).rejects.toMatchObject({
      name: "ApiError",
      status: 401,
      detail: "Invalid credentials",
      code: "invalid_credentials",
    });
    expect(getAccessToken()).toBeNull();
  });

  it("clears the token when refresh fails", async () => {
    fetchMock.mockResolvedValue(
      jsonResponse(401, { detail: "Session expired" }),
    );

    await expect(refreshSession()).rejects.toBeInstanceOf(ApiError);
    expect(getAccessToken()).toBeNull();
  });

  it("restores the session before an authenticated request when token is missing", async () => {
    fetchMock
      .mockResolvedValueOnce(
        jsonResponse(200, { access_token: "restored-token" }),
      )
      .mockResolvedValueOnce(
        jsonResponse(200, {
          id: "1",
          email: "a@example.com",
          display_name: "A",
          locale: "uz",
          daily_goal_lessons: 1,
          role: "learner",
        }),
      );

    const user = await fetchCurrentUser();

    expect(user.email).toBe("a@example.com");
    expect(getAccessToken()).toBe("restored-token");
    const urls = fetchMock.mock.calls.map(([url]) => String(url));
    expect(urls).toEqual([
      "http://localhost:8000/api/v1/auth/refresh",
      "http://localhost:8000/api/v1/users/me",
    ]);
    const [, init] = fetchMock.mock.calls[1] as [string, RequestInit];
    expect(new Headers(init.headers).get("Authorization")).toBe(
      "Bearer restored-token",
    );
  });

  it("shares one refresh across concurrent authenticated requests", async () => {
    fetchMock.mockImplementation(async (url: string) =>
      String(url).includes("/auth/refresh")
        ? jsonResponse(200, { access_token: "shared-token" })
        : jsonResponse(200, {
            id: "1",
            email: "a@example.com",
            display_name: "A",
            locale: "uz",
            daily_goal_lessons: 1,
            role: "learner",
          }),
    );

    await Promise.all([fetchCurrentUser(), fetchCurrentUser()]);

    const urls = fetchMock.mock.calls.map(([url]) => String(url));
    expect(urls.filter((url) => url.includes("/auth/refresh"))).toHaveLength(1);
    expect(urls.filter((url) => url.includes("/users/me"))).toHaveLength(2);
  });
});
