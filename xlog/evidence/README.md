# Evidence Artifacts

Evidence directories are the audit trail for each law slice.

Expected layout:

```text
evidence/
  <slice-id>/
    source-fetch-log.yaml
    source-claims.yaml
    grounding-ledger.yaml
    evidence-manifest.yaml
    qa-set.yaml
    qa-run.yaml
    validation-report.md
    explain/
    transcripts/
    review/
```

Retention rules:

- Keep raw command transcripts or stable summaries sufficient to reproduce the
  validation result.
- Link every evidence file from the PR or discussion.
- Do not replace old evidence silently after human review; create a new
  iteration entry.
- Source text acquisition must be traceable to Sefaria MCP.
- Evidence files are part of merge scope.

