/-
JSON → `Snapshot` loader.

We use Lean core's `Lean.Data.Json`. Errors are surfaced as
`Except String Snapshot` so callers can record "snapshot load failed"
as an `artifact-mismatch` rather than crashing.
-/

import Lean.Data.Json
import Mistaber.Reflected.Snapshot

namespace Mistaber.Reflected

open Lean

/-- Pull a string field. -/
private def jstr (j : Json) (k : String) : Except String String :=
  j.getObjValAs? String k

/-- Pull a Nat field with a 0 default (used for line numbers when the
extractor couldn't determine one). -/
private def jnat (j : Json) (k : String) : Except String Nat :=
  match j.getObjValAs? Nat k with
  | .ok n    => pure n
  | .error _ => pure 0

private def decodeProv (j : Json) : Except String Prov := do
  let sourceFile ← jstr j "source_file"
  let sourceLine ← jnat j "source_line"
  let phase      ← jstr j "phase"
  return { sourceFile, sourceLine, phase }

private def decodeList (j : Json) (k : String) (f : Json → Except String α) :
    Except String (List α) := do
  match j.getObjVal? k with
  | .ok jv =>
      let arr ← jv.getArr?
      arr.toList.mapM f
  | .error _ => pure []

/-- Decode a typed RPropTerm record. -/
private def decodeRPropTerm (j : Json) : Except String RPropTerm := do
  let predicate ← jstr j "predicate"
  let args ← decodeList j "args" (fun v => v.getStr?)
  return { predicate, args }

/-- Decode a tagged-arg object emitted by the Python extractor.
Shape: `{"value": <string>, "is_variable": <bool>}`. See
`tools/lean_audit/rule_head_extract.py:_tag_arg` for the emitter
side. Milestone 5 Phase 5 reconciliation (2026-04-22). -/
private def decodeRTaggedArg (j : Json) : Except String RTaggedArg := do
  let value ← jstr j "value"
  let isVariable ←
    match j.getObjValAs? Bool "is_variable" with
    | .ok b    => pure b
    | .error e => .error s!"is_variable: {e}"
  return { value, isVariable }

/-- Decode an `RRuleHead` record — tagged-args variant used for
`RRule.head`. Milestone 5 Phase 5 reconciliation (2026-04-22). -/
private def decodeRRuleHead (j : Json) : Except String RRuleHead := do
  let predicate ← jstr j "predicate"
  let args ← decodeList j "args" decodeRTaggedArg
  return { predicate, args }

private def decodeWorld (j : Json) : Except String RWorld := do
  return { name := ← jstr j "name", prov := ← decodeProv (← j.getObjVal? "prov") }

private def decodeEdge (j : Json) : Except String REdge := do
  return { child  := ← jstr j "child"
           parent := ← jstr j "parent"
           prov   := ← decodeProv (← j.getObjVal? "prov") }

/-- Decode an `RSourceChain` from the per-rule `source_chain` object
emitted by `tools/lean_audit/extract_snapshot.py:_attach_source_chains`.
Shape: `{makor: [str], madrega: str}`. Missing `source_chain` is
tolerated (default empty chain) so older snapshots predating M7
Phase 7C load as degenerate rather than decode-error, matching the
loader's convention for optional fields introduced post-hoc. The
Python extractor at HEAD always emits the field, so degenerate load
only fires on pre-7C pins. -/
private def decodeRSourceChain (j : Json) : Except String RSourceChain := do
  let makor ← decodeList j "makor" (fun v => v.getStr?)
  let madrega ←
    match j.getObjValAs? String "madrega" with
    | .ok s    => pure s
    | .error _ => pure ""
  return { makor, madrega }

private def decodeRule (j : Json) : Except String RRule := do
  let id ← jstr j "id"
  -- Milestone 5 Phase 5 reconciliation (2026-04-22): the head field
  -- now carries tagged args, decoded via `decodeRRuleHead`.
  let head ← decodeRRuleHead (← j.getObjVal? "head")
  -- M7 Phase 7C: optional `source_chain` subobject. Missing key →
  -- empty chain (graceful degrade for pre-7C snapshots; HEAD
  -- extractor always emits it).
  let sourceChain ←
    match j.getObjVal? "source_chain" with
    | .ok sj   => decodeRSourceChain sj
    | .error _ => pure ({ makor := [], madrega := "" } : RSourceChain)
  let prov ← decodeProv (← j.getObjVal? "prov")
  return { id, head, sourceChain, prov }

private def decodeScope (j : Json) : Except String RScope := do
  return { rule  := ← jstr j "rule"
           world := ← jstr j "world"
           prov  := ← decodeProv (← j.getObjVal? "prov") }

private def decodeOverride (j : Json) : Except String ROverride := do
  return { loser  := ← jstr j "loser"
           winner := ← jstr j "winner"
           world  := ← jstr j "world"
           mode   := ← jstr j "mode"
           prov   := ← decodeProv (← j.getObjVal? "prov") }

private def decodeMakor (j : Json) : Except String RMakor := do
  return { rule   := ← jstr j "rule"
           kind   := ← jstr j "kind"
           ref    := ← jstr j "ref"
           source := ← jstr j "source"
           prov   := ← decodeProv (← j.getObjVal? "prov") }

private def decodeMadrega (j : Json) : Except String RMadrega := do
  return { rule  := ← jstr j "rule"
           level := ← jstr j "level"
           prov  := ← decodeProv (← j.getObjVal? "prov") }

private def decodeSafek (j : Json) : Except String RSafek := do
  return { rule       := ← jstr j "rule"
           world      := ← jstr j "world"
           resolution := ← jstr j "resolution"
           prov       := ← decodeProv (← j.getObjVal? "prov") }

private def decodeGroundAccessible (j : Json) : Except String RGroundAccessible := do
  return { child := ← jstr j "C", parent := ← jstr j "P" }

private def decodeGroundActive (j : Json) : Except String RGroundActive := do
  return { rule := ← jstr j "R", world := ← jstr j "W" }

private def decodeGroundScope (j : Json) : Except String RGroundScope := do
  return { rule := ← jstr j "R", world := ← jstr j "W" }

private def decodeGroundOverride (j : Json) : Except String RGroundOverride := do
  return { loser := ← jstr j "L", winner := ← jstr j "WIN", world := ← jstr j "W" }

private def decodeGroundOverridden (j : Json) : Except String RGroundOverridden := do
  return { prop := ← jstr j "P", world := ← jstr j "W" }

private def decodeLevel (j : Json) : Except String RLevel := do
  return { world := ← jstr j "world"
           level := ← jnat j "level" }

/-- Decode an `RHoldsOrigin` from the JSON origin record emitted by
`tools/lean_audit/atom_normalize.py`. The normalizer always produces
`{ "kind": "asserted" | "endorsed" | "inherited" }`, with a
`"world"` field present only for the `inherited` case. -/
private def decodeRHoldsOrigin (j : Json) : Except String RHoldsOrigin := do
  let kind ← jstr j "kind"
  match kind with
  | "asserted" => return .asserted
  | "endorsed" => return .endorsed
  | "inherited" =>
      let w ← jstr j "world"
      return .inherited w
  | other      => .error s!"unknown holds_via origin kind: {other}"

/-- Decode a typed RHoldsAtom row. Expected JSON shape:
    `{predicate, args, world}`. -/
private def decodeRHoldsAtom (j : Json) : Except String RHoldsAtom := do
  let world ← jstr j "world"
  let term ← decodeRPropTerm j  -- predicate + args live on the same object
  return { term, world }

/-- Decode a typed RHoldsViaAtom row. Expected JSON shape:
    `{origin:{kind,...}, predicate, args, world, immediate_rule, source_rule}`.

    M12 Phase 12B.2: `immediate_rule` and `source_rule` are mandatory in
    the snapshot emitted by `tools/lean_audit/atom_normalize.py`; the
    extractor guarantees every `holds_via_typed` row is decorated (even
    if the producer emitted an empty string for the unreachable
    unpaired case). The Lean side relies on the string presence, not
    the value itself, for schema stability. -/
private def decodeRHoldsViaAtom (j : Json) : Except String RHoldsViaAtom := do
  let originJ ← j.getObjVal? "origin"
  let origin ← decodeRHoldsOrigin originJ
  let world ← jstr j "world"
  let term ← decodeRPropTerm j
  let immediateRule ← jstr j "immediate_rule"
  let sourceRule ← jstr j "source_rule"
  return { origin, term, world, immediateRule, sourceRule }

/-- Decode an `RSafekDoraitaBodyWitness` record. The Python emitter
produces a flat object at `tools/lean_audit/atom_normalize.py::
_build_safek_doraita_body_witness`; all five fields are mandatory.
Milestone 6 Phase B (Task 7). -/
private def decodeRSafekDoraitaBodyWitness (j : Json) :
    Except String RSafekDoraitaBodyWitness := do
  let world   ← jstr j "world"
  let action  ← jstr j "action"
  let subject ← jstr j "subject"
  let context ← jstr j "context"
  let madrega ← jstr j "madrega"
  return { world, action, subject, context, madrega }

/-- Decode an `RDeriveBodyWitness` from the JSON `body_witness`
field on an accepted `derives_typed` row.

Schema (matches `atom_normalize.py::_normalize_derives` after M7
Phase 7A's `.absent` retirement):
  * `{kind: "safek_doraita_chumra", world, action, subject, context, madrega}`
  * `{kind: "active_rule_conditions", rule, world, conditions_met_flag}`

Fails closed on any other `kind` — the Python strict gate already
rejects rows with a missing or non-content-bearing body witness, and
emitting a new `kind` without extending this inductive is a
schema-drift bug we surface via `lake exe MistaberAudit`'s decode
error rather than silently collapsing. The legacy `"absent"` kind
is REJECTED here as a schema-drift marker — any snapshot that still
carries it is pre-M7 and must be re-extracted. -/
private def decodeRDeriveBodyWitness (j : Json) :
    Except String RDeriveBodyWitness := do
  let kind ← jstr j "kind"
  match kind with
  | "safek_doraita_chumra" =>
      let w ← decodeRSafekDoraitaBodyWitness j
      return .safekDoraitaChumra w
  | "active_rule_conditions" =>
      let rule ← jstr j "rule"
      let world ← jstr j "world"
      let conditionsMetFlag ←
        match j.getObjValAs? Bool "conditions_met_flag" with
        | .ok b    => pure b
        | .error e => .error s!"conditions_met_flag: {e}"
      return .activeRuleConditions rule world conditionsMetFlag
  | other => .error s!"unknown derive body_witness kind: {other}"

/-- Decode a typed RDerivesAtom row. `witness_rule` is mandatory on
accepted rows (spec §6.3 / F3 contract — the Python normalizer
rejects any derives atom for which no rule with a matching scope
entry exists).

Milestone 6 Phase B (Task 7): `body_witness` is now also mandatory.
The Python normalizer always emits one of the two schemas above on
accepted rows. -/
private def decodeRDerivesAtom (j : Json) : Except String RDerivesAtom := do
  let world ← jstr j "world"
  let term ← decodeRPropTerm j
  let witnessRule ← jstr j "witness_rule"
  let bodyJ ← j.getObjVal? "body_witness"
  let bodyWitness ← decodeRDeriveBodyWitness bodyJ
  return { world, term, witnessRule, bodyWitness }

/-- Decode a typed RSafekAtom row. -/
private def decodeRSafekAtom (j : Json) : Except String RSafekAtom := do
  return { kind    := ← jstr j "kind"
           world   := ← jstr j "world"
           action  := ← jstr j "action"
           subject := ← jstr j "subject"
           context := ← jstr j "context" }

/-- Decode a typed RUnresolvedSafek row. Mirrors the Python emitter
shape `{world, action, subject, context}` at
`tools/lean_audit/atom_normalize.py` M7 Phase 7B. -/
private def decodeRUnresolvedSafek (j : Json) : Except String RUnresolvedSafek := do
  return { world   := ← jstr j "world"
           action  := ← jstr j "action"
           subject := ← jstr j "subject"
           context := ← jstr j "context" }

/-- Decode a per-class `{raw, typed, unsupported}` count record.
Note: `jnat` is permissive — missing/malformed numeric fields
default to 0. This mirrors the existing loader convention; a
malformed snapshot becomes an all-zeros view on the Lean side, but
the Python strict gate at
`tools/lean_audit/generate_report.py:222-270` fails first on the
source-of-truth side, so the honest-floor property is preserved. -/
private def decodeRClassCounts (j : Json) : Except String RClassCounts := do
  let raw         ← jnat j "raw"
  let typed       ← jnat j "typed"
  let unsupported ← jnat j "unsupported"
  return { raw, typed, unsupported }

/-- Decode the four-class `normalization_counts` JSON object. -/
private def decodeRNormalizationCounts (j : Json) :
    Except String RNormalizationCounts := do
  let holds    ← decodeRClassCounts (← j.getObjVal? "holds")
  let holdsVia ← decodeRClassCounts (← j.getObjVal? "holds_via")
  let derives  ← decodeRClassCounts (← j.getObjVal? "derives")
  let safek    ← decodeRClassCounts (← j.getObjVal? "safek")
  return { holds, holdsVia, derives, safek }

private def decodeScenario (j : Json) : Except String RScenario := do
  return { id           := ← jstr j "id"
           world        := ← jstr j "world"
           path         := ← jstr j "path"
           status       := ← jstr j "status"
           durationMs   := ← jnat j "duration_ms"
           -- Milestone 4: decode the typed_* arrays, not the raw
           -- string lists. The raw lists still live on the JSON for
           -- the Python count-preservation gate but the Lean side
           -- consumes only the typed shape (§5.1 / I3).
           holds        := ← decodeList j "holds_typed"     decodeRHoldsAtom
           holdsVia     := ← decodeList j "holds_via_typed" decodeRHoldsViaAtom
           derives      := ← decodeList j "derives_typed"   decodeRDerivesAtom
           safek        := ← decodeList j "safek_typed"     decodeRSafekAtom
           -- M7 Phase 7B: ingest the typed `unresolved_safek_typed`
           -- list so the universal safek bridge theorem can range
           -- over (world, action, subject, context) tuples decidably.
           -- Missing field tolerated (default empty list) — older
           -- snapshots predating the Python-side typing emit no key
           -- and must classify as "no unresolved safek" rather than
           -- a decode error; this keeps the Lean loader's
           -- fail-closed contract on *mandatory* fields while letting
           -- the gate's non-vacuity posture degrade gracefully on
           -- pre-7B extractor runs.
           unresolvedSafek :=
             ← decodeList j "unresolved_safek_typed" decodeRUnresolvedSafek
           -- Milestone 5 Phase 7: ingest per-class count triples so
           -- `typed_atom_count_preserved` has a structural anchor.
           normalizationCounts :=
             ← decodeRNormalizationCounts
                 (← j.getObjVal? "normalization_counts")
           errorKind    := ← jstr j "error_kind"
           errorMessage := ← jstr j "error_message" }

/-- Decode the ``grounded`` subtree.

Contract (matches `Bridge.Grounded.isNormalisedUnavailable`):
when ``available = false`` we discard any atoms the JSON might
carry and return empty lists. This guarantees the on-the-wire shape
that the Lean-side `grounded_unavailable_lists_empty` theorem
operates over — the extractor never ships `available = false` with
non-empty atoms either, so this tightening only affects adversarial
inputs. -/
private def decodeGrounded (j : Json) : Except String RGrounded := do
  -- `available` field is mandatory even when the run failed — that's
  -- how we distinguish "grounded layer disabled" from "zero atoms".
  let available ←
    match j.getObjValAs? Bool "available" with
    | .ok b    => pure b
    | .error _ => pure false
  let cliVersion ←
    match j.getObjValAs? String "cli_version" with
    | .ok s    => pure s
    | .error _ => pure ""
  let unavailReason ←
    match j.getObjValAs? String "reason" with
    | .ok s    => pure s
    | .error _ => pure ""
  let errors ← decodeList j "errors" (fun v => v.getStr?)
  if !available then
    -- Normalise the unavailable shape: drop whatever atoms may be
    -- present in the JSON and return the canonical empty layer.
    return { available := false, cliVersion, unavailReason,
             accessible := [], activeInWorld := [], scope := [],
             override_ := [], overridden := [], errors }
  let atomsJ ←
    match j.getObjVal? "atoms" with
    | .ok v    => pure v
    | .error _ => pure (Json.mkObj [])
  let accessible    ← decodeList atomsJ "accessible"      decodeGroundAccessible
  let activeInWorld ← decodeList atomsJ "active_in_world" decodeGroundActive
  let scope         ← decodeList atomsJ "scope"           decodeGroundScope
  let override_     ← decodeList atomsJ "override"        decodeGroundOverride
  let overridden    ← decodeList atomsJ "overridden"      decodeGroundOverridden
  return { available, cliVersion, unavailReason,
           accessible, activeInWorld, scope, override_, overridden, errors }

/-- Top-level decoder. -/
def decodeSnapshot (j : Json) : Except String Snapshot := do
  let commitSha    ← jstr j "commit_sha"
  let snapshotHash ← jstr j "snapshot_hash"
  let worlds       ← decodeList j "worlds"      decodeWorld
  let edges        ← decodeList j "edges"       decodeEdge
  let rules        ← decodeList j "rules"       decodeRule
  let scopes       ← decodeList j "scopes"      decodeScope
  let overrides    ← decodeList j "overrides"   decodeOverride
  let makor        ← decodeList j "makor"       decodeMakor
  let madrega      ← decodeList j "madrega"     decodeMadrega
  let safekCases   ← decodeList j "safek_cases" decodeSafek
  let groundedJ    ←
    match j.getObjVal? "grounded" with
    | .ok v    => pure v
    | .error _ => pure (Json.mkObj [("available", Json.bool false)])
  let grounded     ← decodeGrounded groundedJ
  let scenarios    ← decodeList j "scenarios" decodeScenario
  let levelAssignment ← decodeList j "level_assignment" decodeLevel
  let unsupported  ← decodeList j "unsupported" (fun v => v.getStr?)
  return { commitSha, snapshotHash, worlds, edges, rules, scopes,
           overrides, makor, madrega, safekCases, grounded,
           levelAssignment, scenarios, unsupported }

/-- Convenience: read + parse + decode in one step. Any I/O or parse
error is surfaced to the caller. -/
def loadFromFile (path : System.FilePath) : IO (Except String Snapshot) := do
  try
    let content ← IO.FS.readFile path
    match Json.parse content with
    | .ok j     => pure (decodeSnapshot j)
    | .error e  => pure (.error s!"JSON parse: {e}")
  catch ex =>
    pure (.error s!"IO: {ex.toString}")

end Mistaber.Reflected
