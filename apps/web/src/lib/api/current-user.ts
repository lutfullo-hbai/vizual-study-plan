import {
  ApiError,
  fetchCurrentUser,
  getAccessToken,
  refreshSession,
  type UserProfile,
} from "./client";

/**
 * Returns the signed-in user, or null for guests. Restores the session from
 * the refresh cookie when there is no in-memory access token, and retries
 * once after a refresh when the profile request is rejected.
 */
export async function loadCurrentUser(): Promise<UserProfile | null> {
  if (!getAccessToken()) {
    try {
      await refreshSession();
    } catch {
      return null;
    }
  }

  try {
    return await fetchCurrentUser();
  } catch (error) {
    if (!(error instanceof ApiError) || error.status !== 401) {
      return null;
    }
  }

  try {
    await refreshSession();
    return await fetchCurrentUser();
  } catch {
    return null;
  }
}
