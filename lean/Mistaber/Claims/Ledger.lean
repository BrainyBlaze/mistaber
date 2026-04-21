/-
In-Lean view of the YAML claim ledger.

The YAML at `lean/claims/ledger.yaml` is the durable source of truth.
This module exposes a typed representation of one ledger entry plus a
JSON decoder so that — when a future milestone wires Lean to read the
ledger directly — the schema is already fixed.

We deliberately do NOT parse YAML inside Lean. The YAML is consumed by
`tools/lean_audit/generate_report.py` on the Python side; the Lean
audit binary emits its own `audit/lean_summary.json` and the Python
generator cross-checks the two. If a future milestone needs ledger
data inside Lean, it should emit a canonical JSON copy from
`generate_report.py` rather than introducing a Lean YAML parser.
-/

import Lean.Data.Json
import Mistaber.Claims.Status

namespace Mistaber.Claims

/-- A single ledger entry.

* `id`           — stable hyphen-case identifier, e.g. `paper.sec5.soundness`.
* `sourceForm`   — the original wording (paper/doc text or code excerpt).
* `sourceRef`    — where `sourceForm` was pulled from (file + section/line).
* `formalTarget` — the Lean declaration name that encodes this claim.
                   For non-formalisable entries this is the empty string.
* `classes`      — §4.2 tags.
* `status`       — §4.3 classification.
* `repairNote`   — populated when `formalTarget` rewrites `sourceForm`.
-/
structure LedgerEntry where
  id           : String
  sourceForm   : String
  sourceRef    : String
  formalTarget : String
  classes      : List String
  status       : ProofStatus
  repairNote   : String := ""
deriving Repr

/-- The full ledger as a flat list. -/
structure Ledger where
  entries : List LedgerEntry
deriving Repr

namespace Ledger

/-- Decode one entry from a `Lean.Json` value. -/
def decodeEntry (j : Lean.Json) : Except String LedgerEntry := do
  let id           ← j.getObjValAs? String "id"
  let sourceForm   ← j.getObjValAs? String "source_form"
  let sourceRef    ← j.getObjValAs? String "source_ref"
  let formalTarget ← j.getObjValAs? String "formal_target"
  let classesJson  ← j.getObjVal? "classes"
  let classesArr   ← classesJson.getArr?
  let classes      ← classesArr.toList.mapM (·.getStr?)
  let statusStr    ← j.getObjValAs? String "status"
  let status       ← match ProofStatus.ofString? statusStr with
    | some s => pure s
    | none   => throw s!"unknown status: {statusStr}"
  let repairNote   ←
    match j.getObjValAs? String "repair_note" with
    | .ok s  => pure s
    | .error _ => pure ""
  return { id, sourceForm, sourceRef, formalTarget, classes, status, repairNote }

/-- Decode the full ledger JSON (shape mirrors `lean/claims/ledger.yaml`;
if a future milestone wires Lean to read it, the Python side should
emit a canonical JSON copy rather than introducing a Lean YAML parser). -/
def decode (j : Lean.Json) : Except String Ledger := do
  let arr ← j.getObjVal? "entries"
  let xs  ← arr.getArr?
  let entries ← xs.toList.mapM decodeEntry
  return { entries }

end Ledger

end Mistaber.Claims
