/**
 * GraphQL client configuration for MistaberEngine dashboard.
 *
 * Uses graphql-request for type-safe GraphQL operations.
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

/**
 * Execute a GraphQL query with error handling.
 */
export async function executeQuery<T>(
  query: string,
  variables?: Record<string, unknown>,
): Promise<T> {
  const token = useAuthStore.getState().token;
  const headers: Record<string, string> = {};

  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  try {
    return await graphqlClient.request<T>(query, variables, headers);
  } catch (error) {
    // Extract meaningful error message from GraphQL errors
    if (error instanceof Error && "response" in error) {
      const gqlError = error as {
        response?: { errors?: Array<{ message: string }> };
      };
      const message = gqlError.response?.errors?.[0]?.message || error.message;
      throw new Error(`GraphQL Error: ${message}`);
    }
    throw error;
  }
}
