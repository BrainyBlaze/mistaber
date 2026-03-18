/**
 * GraphQL client with automatic token refresh on auth errors.
 */

import { GraphQLClient } from "graphql-request";
import { useAuthStore } from "@/stores/authStore";

const raw = import.meta.env.VITE_GRAPHQL_ENDPOINT || "/graphql";
const GRAPHQL_ENDPOINT = raw.startsWith("/")
  ? `${window.location.origin}${raw}`
  : raw;

export const graphqlClient = new GraphQLClient(GRAPHQL_ENDPOINT, {
  headers: {
    "Content-Type": "application/json",
  },
});

let refreshPromise: Promise<boolean> | null = null;

async function tryRefreshToken(): Promise<boolean> {
  const { refreshToken, clearAuth } = useAuthStore.getState();
  if (!refreshToken) {
    clearAuth();
    return false;
  }

  try {
    const resp = await fetch(
      `${window.location.origin}/api/auth/refresh`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh_token: refreshToken }),
      },
    );

    if (!resp.ok) {
      clearAuth();
      return false;
    }

    const data = await resp.json();
    const { user } = useAuthStore.getState();
    if (user) {
      useAuthStore.getState().setAuth(data.access_token, data.refresh_token, user);
    }
    return true;
  } catch {
    clearAuth();
    return false;
  }
}

function isAuthError(error: unknown): boolean {
  if (!(error instanceof Error)) return false;
  if ("response" in error) {
    const resp = error as { response?: { status?: number; errors?: Array<{ message: string }> } };
    if (resp.response?.status === 401) return true;
    const msg = resp.response?.errors?.[0]?.message || "";
    if (msg.includes("Authentication required")) return true;
  }
  return false;
}

export async function executeQuery<T>(
  query: string,
  variables?: Record<string, unknown>,
): Promise<T> {
  const doRequest = () => {
    const token = useAuthStore.getState().token;
    const headers: Record<string, string> = {};
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }
    return graphqlClient.request<T>(query, variables, headers);
  };

  try {
    return await doRequest();
  } catch (error) {
    if (!isAuthError(error)) {
      if (error instanceof Error && "response" in error) {
        const gqlError = error as {
          response?: { errors?: Array<{ message: string }> };
        };
        const message =
          gqlError.response?.errors?.[0]?.message || error.message;
        throw new Error(`GraphQL Error: ${message}`);
      }
      throw error;
    }

    if (!refreshPromise) {
      refreshPromise = tryRefreshToken().finally(() => {
        refreshPromise = null;
      });
    }

    const refreshed = await refreshPromise;
    if (!refreshed) {
      throw new Error("Session expired. Please log in again.");
    }

    try {
      return await doRequest();
    } catch (retryError) {
      if (retryError instanceof Error && "response" in retryError) {
        const gqlError = retryError as {
          response?: { errors?: Array<{ message: string }> };
        };
        const message =
          gqlError.response?.errors?.[0]?.message || retryError.message;
        throw new Error(`GraphQL Error: ${message}`);
      }
      throw retryError;
    }
  }
}
