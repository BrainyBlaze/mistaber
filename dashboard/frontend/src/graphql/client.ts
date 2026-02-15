import { GraphQLClient } from "graphql-request";

const raw = import.meta.env.VITE_GRAPHQL_URL ?? "/graphql";
const API_URL = raw.startsWith("/") ? `${window.location.origin}${raw}` : raw;

export const graphqlClient = new GraphQLClient(API_URL);
