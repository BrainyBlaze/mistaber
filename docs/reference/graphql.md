# GraphQL API reference

The Mistaber dashboard exposes a GraphQL endpoint for session / checkpoint /
ontology state used by the React IDE and by agent sessions running inside the
container. Most third-party integrations should go through the REST session
state API (`/api/v1/session-state/*`) instead — GraphQL is primarily used by
the frontend.

## Endpoint

- URL: `POST /graphql`
- Protocol: GraphQL over HTTP with standard `{ "query": "...", "variables": {...} }` body
- Auth: same bearer-token / cookie auth as the REST routes. Unauthenticated
  requests are rejected except for the `health` field.

## Introspection

Schema introspection is enabled in development builds. Fetch the schema with:

```bash
python - <<'PY'
import json, urllib.request
q = {"query": "{ __schema { types { name } } }"}
req = urllib.request.Request(
    "http://localhost:8000/graphql",
    data=json.dumps(q).encode(),
    headers={"Content-Type": "application/json"},
)
print(urllib.request.urlopen(req).read().decode())
PY
```

Or use any GraphQL IDE (Apollo Sandbox, Insomnia, Strawberry's bundled
explorer) pointed at the endpoint.

## Smoke-test

```graphql
query {
  health { status }
}
```

Returns `{ "data": { "health": { "status": "ok" } } }` when the backend is up.

## Key types (summary)

| Type         | What it represents                                                 |
|--------------|--------------------------------------------------------------------|
| `Session`    | A halacha-encoding session with `health`, `phase`, `checkpoints[]`. |
| `Checkpoint` | Per-phase state (`corpus-prep`, `hll-encode`, `validate`, `review`, `commit`). |
| `SourceRef`  | A Sefaria reference logged during `corpus-prep`.                   |
| `Note`       | A human / agent comment pinned to a session phase.                 |
| `HealthState` enum | `healthy | stale | missing_worktree | missing_branch | unrecoverable | deleted`. See `docs/superpowers/specs/2026-04-20-session-health-design.md`. |

The authoritative schema is whatever the backend builds at runtime from the
Strawberry resolvers under `dashboard/backend/app/graphql/`. Run introspection
against a live instance for the current surface.

## Mutations of note

- `hardDeleteSession(sessionId: ID!)` — owner-gated permanent delete, only
  permitted for `UNRECOVERABLE` or already-soft-deleted sessions. See
  `dashboard/backend/app/services/session_service.py:hard_delete_session`.
- `restoreDeletedSession(sessionId: ID!)` — un-soft-deletes a session the
  owner previously removed.
- `syncSession`, `mergeBranchIntoMain` — non-destructive session operations
  that the frontend surfaces without confirmation dialogs by design.

## Extending the schema

When you add a field on `Session` or a mutation, update the matching
TypeScript interface in `dashboard/frontend/src/lib/graphql-operations.ts` in
the same commit. The review instructions in
`.github/instructions/20-backend.instructions.md` enforce this at PR time.
