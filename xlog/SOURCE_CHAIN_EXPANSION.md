# Source Chain Expansion Gate

## Finding

The current syllabus bundle has mechanically valid Shulchan Arukh slice evidence,
but the source chain is not complete enough for semantic human validation under
the intended Mistaber XLOG standard.

Observed current pattern:

- `source-fetch-log.yaml` records Sefaria MCP fetches.
- Direct fetched text is generally limited to Shulchan Arukh siman/seif text and
  English translations when available.
- `seif-links.json` records linked references, including commentaries and
  upstream sources.
- Linked references are usually not fetched as full text and not incorporated
  into the source-claim chain.

This means the bundle records linked source candidates, but it does not yet
build a full source chain from the major linked texts.

## Standard

For a slice to be ready for human semantic validation, source evidence must
include the primary Shulchan Arukh text plus the relevant upstream and commentary
texts needed to justify the interpretation.

Commentary expansion is semantic work, not a documentation supplement.
Commentaries can introduce new distinctions, authority worlds, exceptions,
examples, boundary cases, provenance chains, and derived rules. Therefore every
slice that was encoded from a Shulchan-Arukh-first evidence package must be
re-encoded in a second iteration after linked-source expansion, even when the
first-pass XLOG program is machine-valid.

Relevant source families include, when present and relevant:

- Rema on the same seif;
- Siftei Kohen / Shach;
- Turei Zahav / Taz;
- Beur HaGra;
- Kaf HaChayim;
- Pri Megadim and other major linked commentaries;
- Tur;
- Mishneh Torah / Rambam;
- Talmud;
- Mishnah;
- Tanakh verses.

The agent must not fetch every link indiscriminately. It must select relevant
major sources from the link inventory, fetch their text through Sefaria MCP, and
record why each selected or skipped source matters.

## Gate Status

Until this expansion pass is complete:

- machine XLOG validation may remain `pass`;
- human semantic review should be considered not ready;
- merge must remain blocked;
- existing PRs should not be approved based only on Shulchan Arukh text and link
  inventory;
- review bodies that imply all relevant source material was fetched must be
  refreshed.

## Required Per-Slice Artifacts

Each slice must add:

- `linked-source-selection.yaml`
- expanded `source-fetch-log.yaml`
- fetched linked-source text artifacts under `sources/linked/`
- updated `source-claims.yaml`
- updated `evidence-manifest.yaml`
- updated `review/pr-body.md`
- refreshed `validation-report.md`

## Linked Source Selection

For every `seif-links.json`, create a selection file with:

- all major linked refs discovered;
- selected refs;
- skipped refs with reason;
- relevance class;
- source family;
- whether full text was fetched;
- source claims created or updated from the linked text.

Use [templates/linked-source-selection.yaml](templates/linked-source-selection.yaml).

## Expansion Workflow

For each slice in syllabus order:

1. Parse `seif-links.json`.
2. Classify links by family and relevance.
3. Select major linked sources needed for interpretation.
4. Fetch selected linked-source texts through Sefaria MCP only.
5. Add every fetch to `source-fetch-log.yaml`.
6. Store linked texts under `sources/linked/`.
7. Update `source-claims.yaml` to distinguish:
   - primary Shulchan Arukh claims;
   - commentary claims;
   - upstream derivation claims;
   - disagreement or interpretation claims.
8. Re-run semantic decomposition from the expanded source chain.
9. Re-run ontology grounding for all public predicates, worlds, authority
   contexts, and rule intents.
10. Re-encode the slice in XLOG as a second iteration. The re-encoding may
    preserve first-pass rules only after they have been explicitly checked
    against the expanded commentary evidence.
11. Refresh scenarios for any new semantics, authority worlds, exceptions,
    boundary cases, or provenance paths introduced by the commentary layer.
12. Rerun validation for the full slice, not only for changed files.
13. Refresh the PR body and evidence manifest.

## Mandatory Second-Pass Re-Encoding

The second pass is required for every slice because commentary may change what
the law means, not merely why it is sourced.

The second-pass agent must record one outcome per first-pass claim and rule:

- `preserved`: expanded sources support the existing encoding without semantic
  change;
- `refined`: expanded sources add conditions, exceptions, authority scope,
  provenance, or boundary cases;
- `split`: expanded sources require separate authority worlds or distinct rule
  branches;
- `rejected`: expanded sources show the first-pass claim or rule was not
  faithful;
- `escalated`: expanded sources create a domain question that cannot be resolved
  by the agent.

Human review readiness requires this second-pass ledger. A slice must not move
to `awaiting_human` merely because first-pass `xlog run` scenarios passed.

## Labels And States

Recommended PR label:

- `source-chain-expansion-required`

Recommended ledger state while expanding:

- keep `machine_status: pass` only if XLOG validation remains green;
- set `human_status: source_chain_expansion_required`;
- do not move to `human_approved` until refreshed evidence is reviewed.

## Completion Criteria

The expansion pass is complete for a slice only when:

- selected linked sources have fetched text artifacts;
- skipped major links have reasons;
- source claims cite the expanded chain where relevant;
- every first-pass claim and rule has a second-pass outcome;
- ontology grounding was rerun after commentary expansion;
- XLOG was re-encoded or explicitly preserved claim-by-claim from the expanded
  evidence;
- review body links to the expanded source evidence;
- validation report states the second-pass re-encoding result;
- human review is requested against the refreshed evidence.
