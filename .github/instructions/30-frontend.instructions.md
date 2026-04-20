---
applyTo: "dashboard/frontend/**/*.ts,dashboard/frontend/**/*.tsx,dashboard/frontend/**/*.js,dashboard/frontend/**/*.jsx"
---

# Mistaber — frontend (React / TypeScript / Vite) PR review

Applies to `dashboard/frontend/src/`. Layers on top of `00-base.instructions.md`.

## 1. GraphQL query + type co-evolution `[IMPORTANT]`, `[CRITICAL]` when noted

Every GraphQL operation lives in `dashboard/frontend/src/lib/graphql-operations.ts`. When adding or modifying a query/mutation:

- The operation string and its `*Response` TypeScript interface must both be updated in the same commit.
- The corresponding hook in `dashboard/frontend/src/hooks/useGraphQL.ts` must import both the operation constant and the response type.
- If a new field is added to `GqlSession` or any shared GraphQL type, **every** query that returns that type and needs the field must select it. (Partial selections are acceptable for queries that don't care about the field — do not force universal selection.)
- Removing a field from a response type while the query still selects it: `[CRITICAL]` — runtime parse error.
- Adding a field to `GqlSession` as non-optional (`field: X`, not `field?: X`) while any query that returns `GqlSession` does NOT select it: `[CRITICAL]` — the consuming component will get `undefined` at runtime.

## 2. Session-list UX parity with health enum `[IMPORTANT]`

Touching `dashboard/frontend/src/components/Sidebar/SessionsPanel.tsx` (or any session list/detail component):

- The `HEALTH_CONFIG` table must cover all six `HealthState` values: `HEALTHY`, `STALE`, `MISSING_WORKTREE`, `MISSING_BRANCH`, `UNRECOVERABLE`, `DELETED`. Missing entries: `[CRITICAL]` — unknown health states will crash rendering.
- `UNRECOVERABLE` rows must remain non-clickable (`disabled` / `pointer-events-none` / `opacity-*`). A diff that makes them clickable without an accompanying route to a meaningful detail view: `[IMPORTANT]`.
- The trash-icon "permanently delete" affordance must remain scoped to `UNRECOVERABLE` rows only. A diff that shows the affordance on healthy rows: `[CRITICAL]` — the backend `hard_delete_session` will refuse (safe), but the UI should never suggest the action is possible.
- `MISSING_WORKTREE` rows should surface a "Restore" affordance (even if placeholder). Missing: `[IMPORTANT]`.

## 3. Terminal WebSocket preflight `[CRITICAL]`

Touching `dashboard/frontend/src/components/Terminal/**`:

- The WS `onmessage` handler must detect the structured preflight error payload `{"type":"error","code":"worktree_missing"}` **before** treating data as PTY output, and surface it as a modal — not write it to the xterm buffer.
- Any diff that removes the `receivedAnyData` gate, the JSON parse, or the modal render path: `[CRITICAL]`. See `docs/superpowers/specs/2026-04-20-session-health-design.md` §5.4.

## 4. Confirmation dialogs for destructive actions `[IMPORTANT]`

Any new mutation hook consumer that performs destructive action (delete, hard-delete, discard work, reset) must present a confirmation step (`window.confirm`, shadcn `AlertDialog`, or equivalent). A click-triggered destructive mutation without any confirmation: `[IMPORTANT]`.

Exception: `syncSession` / `mergeBranchIntoMain` — these are recoverable operations; confirmation optional.

## 5. React Query invalidation `[IMPORTANT]`

Every mutation hook in `useGraphQL.ts` must invalidate the relevant read queries on success — typically `queryClient.invalidateQueries({ queryKey: ["sessions"] })` and/or `["activeSession"]`. A new mutation without invalidation: `[IMPORTANT]` — UI will show stale data until manual refresh.

## 6. Type safety `[IMPORTANT]`

- No `: any` on newly introduced props, state, or function parameters — use `unknown` + narrow, or model the type properly. `[IMPORTANT]`.
- No `as any` casts except on boundary-crossing data (external API payloads that can't be typed). A cast inside pure React component code: `[IMPORTANT]`.
- Generic event handlers should use the proper DOM / React types (`React.MouseEvent<HTMLButtonElement>`, etc.), not `any`.

## 7. Accessibility `[IMPORTANT]` — sparingly

- Interactive elements created from `<div>` or `<span>` must carry `role="button"`, `tabIndex`, and a keyboard handler (`onKeyDown` for Enter/Space). A click-only div without keyboard: `[IMPORTANT]`.
- Images / icons conveying meaning should have `aria-label` or adjacent text. `[IMPORTANT]` if a destructive icon (trash, delete) has no accessible name.

Do not flag minor a11y issues on existing components the PR merely touches; flag only on **new** interactive elements the PR introduces.

## 8. Test mocks `[IMPORTANT]` — sparingly

Existing frontend tests are largely broken due to pre-existing mock drift (`AppShell.test.tsx`, `SessionsPanel.test.tsx`, etc.). Do not demand PRs fix unrelated broken tests. Do flag:

- A new component without any test when it has non-trivial logic (state, mutations, conditional rendering). `[IMPORTANT]`.
- A test that mocks a hook the component no longer uses. `[NIT]`.

## 9. `npm run typecheck` must pass `[CRITICAL]`

If the diff introduces TypeScript errors visible via `tsc --noEmit`, block. CI will also run this, but mention it explicitly in the review summary so the author knows the scope.

## 10. What NOT to flag (in addition to 00-base)

- Tailwind class soup that works — no nit-picking `space-y-2` vs `gap-2`.
- Minor prop reordering in JSX.
- Storybook stories, if the repo has them.
- Bundle-size concerns unless the PR adds a large dep.
- Existing pre-refactor patterns in files the PR merely touches — comment only on lines the PR changed or added.
