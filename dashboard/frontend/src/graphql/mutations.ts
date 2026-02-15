import { gql } from "graphql-request";

export const EXECUTE_QUERY_MUTATION = gql`
  mutation ExecuteQuery($pattern: String!, $world: String) {
    executeQuery(pattern: $pattern, world: $world) {
      atoms {
        predicate
        arguments
        world
      }
      groundingTime
      solveTime
      warnings
    }
  }
`;

export const CREATE_SESSION_MUTATION = gql`
  mutation CreateSession($seif: String!) {
    createSession(seif: $seif) {
      id
      seif
      phase
    }
  }
`;

export const ADVANCE_PHASE_MUTATION = gql`
  mutation AdvancePhase($sessionId: String!) {
    advancePhase(sessionId: $sessionId) {
      id
      seif
      phase
    }
  }
`;
