/-
Lean-side audit summary emitter.

Writes `lean/audit/lean_summary.json` containing the list of ledger
targets the Lean side is aware of and the axiom surface of each
`proved` target. The Python report generator fuses this with the ledger
YAML to produce the final `lean/audit/report.{md,json}`.
-/

import Lean.Data.Json
import Mistaber.Claims.Status

namespace Mistaber.Report

open Lean

/-- One row in the Lean-emitted audit summary. -/
structure Row where
  claimId       : String
  formalTarget  : String
  status        : Mistaber.Claims.ProofStatus
  axiomsUsed    : List String
  sorryReached  : Bool
deriving Repr

/-- Serialize a row as JSON. Keys are kebab-case to match the
Python-side schema. -/
def Row.toJson (r : Row) : Json :=
  Json.mkObj
    [ ("claim_id",        Json.str r.claimId)
    , ("formal_target",   Json.str r.formalTarget)
    , ("status",           Json.str r.status.toString)
    , ("axioms_used",     Json.arr (r.axiomsUsed.map Json.str).toArray)
    , ("sorry_reached",   Json.bool r.sorryReached) ]

/-- Write a list of rows to a JSON file with sorted keys. -/
def emit (path : System.FilePath) (rows : List Row) : IO Unit := do
  let body := Json.mkObj [("rows", Json.arr (rows.map Row.toJson).toArray)]
  IO.FS.writeFile path (body.pretty 2 ++ "\n")

end Mistaber.Report
