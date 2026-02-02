import { GraphQLClient } from 'graphql-request'

const API_URL = import.meta.env.VITE_GRAPHQL_URL ?? 'http://localhost:8001/graphql'

export const graphqlClient = new GraphQLClient(API_URL)
