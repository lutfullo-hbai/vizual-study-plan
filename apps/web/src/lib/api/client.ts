import type { components } from "./schema";

export type AuthResponse = components["schemas"]["AuthResponse"];
export type LoginRequest = components["schemas"]["LoginRequest"];
export type RefreshResponse = components["schemas"]["RefreshResponse"];
export type RegisterRequest = components["schemas"]["RegisterRequest"];
export type UserProfile = components["schemas"]["UserProfileOut"];

export class ApiError extends Error {
  readonly status: number;
  readonly code: string | null;
  readonly detail: string;

  constructor(status: number, detail: string, code: string | null = null) {
    super(detail);
    this.name = "ApiError";
    this.status = status;
    this.detail = detail;
    this.code = code;
  }
}

let accessToken: string | null = null;

export function getAccessToken(): string | null {
  return accessToken;
}

export function setAccessToken(token: string | null): void {
  accessToken = token;
}

export function clearAccessToken(): void {
  accessToken = null;
}

export function apiBaseUrl(): string {
  return (
    process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1"
  ).replace(/\/+$/, "");
}

type ProblemJson = {
  detail?: unknown;
  code?: unknown;
  title?: unknown;
};

async function toApiError(response: Response): Promise<ApiError> {
  let detail = `Request failed with status ${response.status}`;
  let code: string | null = null;
  try {
    const problem = (await response.json()) as ProblemJson;
    if (typeof problem.detail === "string" && problem.detail) {
      detail = problem.detail;
    } else if (typeof problem.title === "string" && problem.title) {
      detail = problem.title;
    }
    if (typeof problem.code === "string" && problem.code) {
      code = problem.code;
    }
  } catch {
    // Non-JSON error bodies keep the generic detail above.
  }
  return new ApiError(response.status, detail, code);
}

/** Restores the access token from the refresh cookie when missing (single-flight). */
export async function ensureAccessToken(): Promise<void> {
  if (accessToken) {
    return;
  }
  try {
    await refreshSession();
  } catch {
    // Guest request continues without credentials and surfaces its own error.
  }
}

export async function apiRequest<T>(
  path: string,
  init: RequestInit & { auth?: boolean } = {},
): Promise<T> {
  const { auth = false, headers, body, ...rest } = init;
  if (auth) {
    await ensureAccessToken();
  }
  const requestHeaders = new Headers(headers);
  if (body !== undefined && !requestHeaders.has("Content-Type")) {
    requestHeaders.set("Content-Type", "application/json");
  }
  if (auth && accessToken) {
    requestHeaders.set("Authorization", `Bearer ${accessToken}`);
  }

  const response = await fetch(`${apiBaseUrl()}${path}`, {
    ...rest,
    body,
    headers: requestHeaders,
    credentials: "include",
  });
  if (!response.ok) {
    throw await toApiError(response);
  }
  if (response.status === 204) {
    return undefined as T;
  }
  return (await response.json()) as T;
}

export async function register(
  payload: RegisterRequest,
): Promise<AuthResponse> {
  const result = await apiRequest<AuthResponse>("/auth/register", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  setAccessToken(result.access_token);
  return result;
}

export async function login(payload: LoginRequest): Promise<AuthResponse> {
  const result = await apiRequest<AuthResponse>("/auth/login", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  setAccessToken(result.access_token);
  return result;
}

let refreshInFlight: Promise<RefreshResponse> | null = null;

/**
 * Refresh tokens rotate on every use, so concurrent callers must share one
 * in-flight refresh instead of racing the same cookie.
 */
export function refreshSession(): Promise<RefreshResponse> {
  if (!refreshInFlight) {
    refreshInFlight = (async () => {
      try {
        const result = await apiRequest<RefreshResponse>("/auth/refresh", {
          method: "POST",
        });
        setAccessToken(result.access_token);
        return result;
      } catch (error) {
        clearAccessToken();
        throw error;
      } finally {
        refreshInFlight = null;
      }
    })();
  }
  return refreshInFlight;
}

export async function logout(): Promise<void> {
  try {
    await apiRequest<void>("/auth/logout", { method: "POST", auth: true });
  } finally {
    clearAccessToken();
  }
}

export async function fetchCurrentUser(): Promise<UserProfile> {
  return apiRequest<UserProfile>("/users/me", { auth: true });
}
