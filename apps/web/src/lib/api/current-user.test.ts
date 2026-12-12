import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { clearAccessToken, setAccessToken } from "./client";
import { loadCurrentUser } from "./current-user";

const USER = {
  id: "1",
  email: "a@example.com",
  display_name: "Admin",
  locale: "uz",
};

function jsonResponse(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

describe("loadCurrentUser", () => {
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

  function urls(): string[] {
    return fetchMock.mock.calls.map(([url]) => String(url));
  }

  it("returns null for guests when refresh fails", async () => {
    fetchMock.mockResolvedValue(
      jsonResponse(401, { detail: "Session expired" }),
    );

    await expect(loadCurrentUser()).resolves.toBeNull();
    expect(urls()).toEqual(["http://localhost:8000/api/v1/auth/refresh"]);
  });

  it("restores the session from the refresh cookie", async () => {
    fetchMock
      .mockResolvedValueOnce(jsonResponse(200, { access_token: "new-access" }))
      .mockResolvedValueOnce(jsonResponse(200, USER));

    await expect(loadCurrentUser()).resolves.toMatchObject({
      display_name: "Admin",
    });
    expect(urls()).toEqual([
      "http://localhost:8000/api/v1/auth/refresh",
      "http://localhost:8000/api/v1/users/me",
    ]);
  });

  it("refreshes once and retries after a 401 profile response", async () => {
    setAccessToken("stale-access");
    fetchMock
      .mockResolvedValueOnce(jsonResponse(401, { detail: "Token expired" }))
      .mockResolvedValueOnce(
        jsonResponse(200, { access_token: "fresh-access" }),
      )
      .mockResolvedValueOnce(jsonResponse(200, USER));

    await expect(loadCurrentUser()).resolves.toMatchObject({
      email: "a@example.com",
    });
    expect(urls()).toHaveLength(3);
  });
});
