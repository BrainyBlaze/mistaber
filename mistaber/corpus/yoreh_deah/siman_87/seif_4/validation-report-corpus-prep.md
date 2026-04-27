---
phase: corpus-prep
siman: 87
seif: 4
passed: true
timestamp: 2026-04-23T08:00:00Z
---

# Validation Report — corpus-prep — YD 87:4

## Result: PASSED (5/5)

### Checklist

| # | Check | Status | Detail |
|---|-------|--------|--------|
| 1 | ≥4 decision types present | ✅ PASS | event_identification, feature_selection, category_assignment, boundary_case ×2 |
| 2 | ≥5 notes logged | ✅ PASS | 6 notes logged |
| 3 | Every Sefaria ref logged | ✅ PASS | SA YD 87:4, Taz 87:5, Shach 87:7-8, KH 87:29-30, Chullin 113b |
| 4 | `@encoding_note` IDs cross-reference YAML decisions | ✅ PASS | ED-87-4-001…005 all present in both YAML and HLL |
| 5 | `corpus-report.md` and `corpus-sources.yaml` exist | ✅ PASS | Both generated |

### Sources Fetched

| Ref | Tool | Role |
|-----|------|------|
| SA YD 87:4 | `get_text` | primary |
| Taz on YD 87:5 | `get_text` | commentary |
| Shach on YD 87:7-8 | `get_text` | commentary |
| Kaf HaChayim 87:29-30 | `get_text` | bitul machloket |
| Chullin 113b | `get_text` | talmudic basis |
| SA YD 81:7 | `get_text` | reviewed; rejected as architecturally redundant |
| Ketubot 60a | `get_text` | reviewed; rejected as architecturally redundant |
