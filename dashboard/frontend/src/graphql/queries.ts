import { gql } from "graphql-request";

export const HEALTH_QUERY = gql`
  query Health {
    health {
      status
      version
    }
  }
`;

export const PREDICATES_QUERY = gql`
  query Predicates($domain: String, $search: String) {
    predicates(domain: $domain, search: $search) {
      name
      arity
      domain
      signature
      description
    }
  }
`;

export const SESSIONS_QUERY = gql`
  query Sessions {
    sessions {
      id
      seif
      phase
      createdAt
    }
  }
`;

export const COVERAGE_QUERY = gql`
  query Coverage {
    coverage {
      code {
        percentage
        covered
        total
      }
      feature {
        percentage
      }
      api {
        percentage
      }
      aggregate
    }
  }
`;

export const SEFARIA_TEXT_QUERY = gql`
  query SefariaText($reference: String!) {
    sefariaText(reference: $reference) {
      reference
      hebrew
      english
    }
  }
`;
