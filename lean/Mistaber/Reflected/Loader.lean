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

private def decodeWorld (j : Json) : Except String RWorld := do
  return { name := ← jstr j "name", prov := ← decodeProv (← j.getObjVal? "prov") }

private def decodeEdge (j : Json) : Except String REdge := do
  return { child  := ← jstr j "child"
           parent := ← jstr j "parent"
           prov   := ← decodeProv (← j.getObjVal? "prov") }

private def decodeRule (j : Json) : Except String RRule := do
  return { id := ← jstr j "id", prov := ← decodeProv (← j.getObjVal? "prov") }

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

private def decodeList (j : Json) (k : String) (f : Json → Except String α) :
    Except String (List α) := do
  match j.getObjVal? k with
  | .ok jv =>
      let arr ← jv.getArr?
      arr.toList.mapM f
  | .error _ => pure []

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
  let unsupported  ← decodeList j "unsupported" (fun v => v.getStr?)
  return { commitSha, snapshotHash, worlds, edges, rules, scopes,
           overrides, makor, madrega, safekCases, unsupported }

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
