# Documentation Update Plan

**Date:** 2026-01-25
**Status:** Draft
**Based on:** Comprehensive Documentation Audit (89 files, ~42,290 lines)

## Executive Summary

This plan addresses documentation gaps identified in the comprehensive audit of the Mistaber project ecosystem. The **critical issue** is the lack of integration between the main documentation site and the newly created mistaber-skills plugin. Users and developers cannot easily discover how the encoding workflow connects to the main system.

### Current State Assessment

| Metric | Score | Notes |
|--------|-------|-------|
| Technical depth | 9/10 | Excellent coverage of architecture, formal logic |
| Organization | 8/10 | Clear structure, logical grouping |
| Completeness | 7/10 | Good technical coverage, gaps in operations |
| User accessibility | 7/10 | Progressive tutorials, good flow |
| **Integration** | **4/10** | **Main-plugin linkage critically weak** |
| **Overall** | **7.5/10** | |

---

## Priority 1: Critical Integration Issues

### 1.1 Create Encoding Workflow Integration Guide

**Problem:** The mistaber-skills plugin (5 skills, 7 hooks, 1 agent) is documented separately with no connection to the main documentation site.

**Solution:** Create a new section in the main docs that introduces the encoding workflow.

**Files to Create:**
```
docs/
└── encoding/
    ├── index.md                    # Encoding workflow overview
    ├── getting-started.md          # How to start encoding halacha
    ├── corpus-preparation.md       # Link to corpus-prep skill
    ├── hll-encoding.md             # Link to hll-encode skill
    ├── validation-testing.md       # Link to validate skill
    ├── review-approval.md          # Link to review skill
    └── commit-finalization.md      # Link to commit skill
```

**Content Structure for `docs/encoding/index.md`:**
```markdown
# Encoding Halacha into Mistaber

This section guides contributors through the systematic encoding of halachic
content into the Mistaber ontology using the **mistaber-skills** Claude Code plugin.

## The Encoding Pipeline

```
Seif Reference → corpus-prep → hll-encode → validate → review → commit
                     ↓              ↓            ↓          ↓
                [CHECKPOINT]  [CHECKPOINT]  [CHECKPOINT]  [CHECKPOINT]
                Human review  Human review  Human review  Final approval
```

## Prerequisites

- Mistaber development environment
- Claude Code with mistaber-skills plugin installed
- Sefaria MCP server configured
- Understanding of [HLL syntax](../reference/hll-language.md)

## Quick Start

1. **Install the encoding plugin:**
   ```bash
   claude plugins add mistaber-skills
   ```

2. **Start an encoding session:**
   ```bash
   claude "I want to encode YD 88:1"
   ```

3. **Follow the guided workflow** through 4 checkpoints

[→ Full Encoding Guide](getting-started.md)
```

**Effort:** 2-3 hours
**Impact:** High - connects users to encoding capability

---

### 1.2 Add Encoding Link to Main Navigation

**Problem:** Users browsing the docs site have no visibility into encoding capabilities.

**Solution:** Update `mkdocs.yml` navigation to include Encoding section.

**File to Modify:** `/home/dev/prj/hsrs/mkdocs.yml`

**Changes:**
```yaml
nav:
  - Home: index.md
  - Getting Started:
    # ... existing ...
  - Tutorials:
    # ... existing ...
  - Encoding:                          # NEW SECTION
    - encoding/index.md
    - Getting Started: encoding/getting-started.md
    - Corpus Preparation: encoding/corpus-preparation.md
    - HLL Encoding: encoding/hll-encoding.md
    - Validation: encoding/validation-testing.md
    - Review & Approval: encoding/review-approval.md
    - Commit: encoding/commit-finalization.md
  - Reference:
    # ... existing ...
```

**Effort:** 30 minutes
**Impact:** High - discoverability

---

### 1.3 Add Cross-References from Tutorials to Encoding

**Problem:** Users learning to write rules don't know about the formal encoding workflow.

**Files to Modify:**
- `/home/dev/prj/hsrs/docs/tutorials/03-writing-rules.md`
- `/home/dev/prj/hsrs/docs/tutorials/04-encoding-machloket.md`
- `/home/dev/prj/hsrs/docs/tutorials/05-extending-ontology.md`

**Add to each file (at bottom):**
```markdown
---

## Next Steps: Production Encoding

For systematic encoding of halacha with human review checkpoints,
see the [Encoding Workflow Guide](../encoding/index.md) which uses
the **mistaber-skills** Claude Code plugin.
```

**Effort:** 30 minutes
**Impact:** Medium - user flow improvement

---

## Priority 2: Content Duplication Cleanup

### 2.1 Consolidate Root-Level Docs

**Problem:** CONTRIBUTING.md, CODE_OF_CONDUCT.md, and CHANGELOG.md exist in both root and `docs/development/`, creating maintenance burden.

**Current State:**
```
/home/dev/prj/hsrs/
├── CONTRIBUTING.md       ← CANONICAL (132 lines)
├── CODE_OF_CONDUCT.md    ← CANONICAL (30 lines)
├── CHANGELOG.md          ← CANONICAL (212 lines)
└── docs/development/
    ├── contributing.md   ← DUPLICATE
    ├── code-of-conduct.md← DUPLICATE
    └── changelog.md      ← DUPLICATE
```

**Solution:** Replace duplicates with includes or redirects.

**Option A: MkDocs Symlinks (Recommended)**
```bash
cd /home/dev/prj/hsrs/docs/development
rm contributing.md code-of-conduct.md changelog.md
ln -s ../../CONTRIBUTING.md contributing.md
ln -s ../../CODE_OF_CONDUCT.md code-of-conduct.md
ln -s ../../CHANGELOG.md changelog.md
```

**Option B: mkdocs-include-markdown-plugin**
```markdown
# Contributing

{%
   include-markdown "../../CONTRIBUTING.md"
%}
```

**Effort:** 1 hour
**Impact:** Medium - reduces maintenance burden

---

### 2.2 Standardize World Hierarchy Diagrams

**Problem:** World hierarchy diagram appears in 3+ locations with slight variations.

**Locations:**
- `/home/dev/prj/hsrs/README.md`
- `/home/dev/prj/hsrs/docs/index.md`
- `/home/dev/prj/hsrs/docs/getting-started/what-is-mistaber.md`

**Solution:** Create a single canonical diagram file that can be included.

**File to Create:** `/home/dev/prj/hsrs/docs/_includes/world-hierarchy.md`

```markdown
```mermaid
graph TD
    base["base<br/><small>Shulchan Aruch</small>"]
    base --> mechaber["Mechaber<br/><small>Sefardi</small>"]
    base --> rema["Rema<br/><small>Ashkenazi</small>"]
    base --> gra["GRA<br/><small>Vilna Gaon</small>"]
    mechaber --> sefardi_yo["Yalkut Yosef<br/><small>Modern Sefardi</small>"]
    rema --> ashk_mb["Mishnah Berurah<br/><small>Modern Ashkenazi</small>"]
    rema --> ashk_ah["Aruch HaShulchan"]
    gra --> ashk_ah
```
```

**Effort:** 1 hour
**Impact:** Low - consistency improvement

---

## Priority 3: Missing Documentation

### 3.1 Create Troubleshooting Guide

**Problem:** No comprehensive troubleshooting documentation exists. Only minimal FAQ.

**File to Create:** `/home/dev/prj/hsrs/docs/getting-started/troubleshooting.md`

**Content Outline:**
```markdown
# Troubleshooting

## Installation Issues
- Python version conflicts
- Clingo installation on different platforms
- Virtual environment setup

## Runtime Errors
- "UNSAT" - contradictory rules
- Grounding errors - unsafe variables
- Memory issues with large ontologies

## Query Issues
- "No results" - missing facts
- Unexpected results - rule scoping
- Performance - slow queries

## Encoding Issues
- HLL compilation errors
- Predicate not found
- World inheritance problems

## Common Fixes
[Quick solutions table]
```

**Effort:** 2-3 hours
**Impact:** High - user experience

---

### 3.2 Create Deployment Guide

**Problem:** No documentation for production deployment.

**File to Create:** `/home/dev/prj/hsrs/docs/development/deployment.md`

**Content Outline:**
```markdown
# Deployment Guide

## Docker Deployment
## Cloud Deployment (AWS/GCP/Azure)
## Performance Tuning
## Monitoring & Logging
## Backup & Recovery
```

**Effort:** 3-4 hours
**Impact:** Medium - operational maturity

---

### 3.3 Expand FAQ Section

**Problem:** Current FAQ is minimal.

**File to Modify:** `/home/dev/prj/hsrs/docs/getting-started/faq.md`

**Add sections:**
- Technical FAQs (10+ Q&As)
- Halachic methodology FAQs
- Contributing FAQs
- Plugin/encoding FAQs

**Effort:** 2 hours
**Impact:** Medium - self-service support

---

## Priority 4: Consistency Improvements

### 4.1 Standardize YAML Frontmatter

**Problem:** Some docs have frontmatter, others don't.

**Standard to enforce:**
```yaml
---
title: Page Title
description: Brief description for SEO
---
```

**Files to Update:** ~30 files missing frontmatter

**Effort:** 1-2 hours
**Impact:** Low - SEO and consistency

---

### 4.2 Fix Stale Links in Examples

**Problem:** `/home/dev/prj/hsrs/examples/README.md` has outdated paths.

**Current (incorrect):**
```markdown
- `docs/guides/tutorials/`
- `docs/guides/case-studies/`
```

**Correct:**
```markdown
- `docs/tutorials/`
- `docs/tutorials/case-studies/`
```

**Effort:** 15 minutes
**Impact:** Low - accuracy

---

### 4.3 Unify Terminology

**Inconsistencies found:**
| Current Usage | Standardize To |
|---------------|----------------|
| posek/poskim (mixed) | "halachic authority" (English), "posek/poskim" (technical) |
| seif/siman (undefined) | Define in glossary, link on first use |
| HSRS (old name) | Mistaber (everywhere) |

**File to Update:** `/home/dev/prj/hsrs/docs/explanation/glossary.md`

**Effort:** 1 hour
**Impact:** Low - clarity

---

## Priority 5: Guidelines Documentation

### 5.1 Create Encoding Guidelines

**Problem:** No formal guidelines for how to approach encoding halacha - methodology, quality standards, decision frameworks.

**Files to Create:**
```
docs/
└── guidelines/
    ├── index.md                      # Guidelines overview
    ├── encoding-methodology.md       # How to approach encoding
    ├── halachic-accuracy.md          # Ensuring correctness
    ├── source-attribution.md         # Makor chain requirements
    ├── machloket-handling.md         # How to encode disputes
    ├── world-scoping.md              # When to use which world
    ├── predicate-selection.md        # Choosing correct predicates
    ├── testing-requirements.md       # What tests are required
    └── review-standards.md           # Quality checklist
```

**Content for `docs/guidelines/encoding-methodology.md`:**
```markdown
# Encoding Methodology Guidelines

## Core Principles

1. **Single Seif Granularity** - Encode one seif at a time
2. **Complete Source Attribution** - Every rule must have makor chain
3. **Multi-World Representation** - Capture all opinions
4. **Human Verification** - Expert review at each checkpoint

## The Encoding Decision Tree

```
Is this a universal ruling (all poskim agree)?
├── YES → Encode in `base` world
└── NO → Is this Mechaber vs Rema?
    ├── YES → Encode in respective worlds with override
    └── NO → Is this a later commentary dispute?
        ├── YES → Use interpretation layer
        └── NO → Create new world if needed
```

## Quality Standards

| Aspect | Requirement |
|--------|-------------|
| Makor chain | Must reach Torah/Takana/Minhag terminus |
| Madrega | Must match source level |
| Tests | Minimum 5 positive, 3 negative, 2 edge cases |
| Review | Halachic expert must approve |
```

**Effort:** 4-5 hours
**Impact:** High - ensures encoding quality

---

### 5.2 Create Halachic Methodology Guide

**Problem:** Encoders need guidance on halachic concepts and how they map to formal logic.

**File to Create:** `/home/dev/prj/hsrs/docs/guidelines/halachic-concepts.md`

**Content Outline:**
```markdown
# Halachic Concepts for Encoders

## Authority Hierarchy
- Torah (d'oraita) - Biblical commandments
- Rabbinic (d'rabanan) - Talmudic enactments
- Minhag - Established customs
- Chumra - Voluntary stringencies

## Madrega Levels
[Detailed explanation with examples]

## Safek (Doubt) Resolution
- ספק דאורייתא לחומרא - Doubt on Torah law: strict
- ספק דרבנן לקולא - Doubt on rabbinic law: lenient

## Machloket Patterns
- Mechaber vs Rema (Sefardi vs Ashkenazi)
- Rishonim disputes (pre-SA)
- Acharonim disputes (post-SA)

## Context Modifiers
- Lechatchila (ab initio) vs Bedieved (post-facto)
- Hefsed (financial loss)
- Shaat hadchak (pressing circumstances)
```

**Effort:** 3-4 hours
**Impact:** High - essential for correct encoding

---

### 5.3 Create Contribution Guidelines for Encoding

**File to Create:** `/home/dev/prj/hsrs/docs/guidelines/contributing-encoding.md`

**Content Outline:**
```markdown
# Contributing Halachic Encodings

## Who Can Contribute
- Halachic knowledge requirements
- Technical requirements
- Review process

## Workflow Overview
1. Claim a seif via GitHub issue
2. Run encoding pipeline with mistaber-skills
3. Submit PR with all artifacts
4. Expert review process
5. Merge and attribution

## Quality Expectations
[Checklist and standards]

## Attribution and Credit
[How contributors are credited]
```

**Effort:** 2 hours
**Impact:** Medium - enables community contributions

---

## Priority 6: Encoding Tutorials

### 6.1 Create Step-by-Step Encoding Tutorial

**Problem:** No hands-on tutorial walking through a complete encoding from start to finish.

**Files to Create:**
```
docs/
└── tutorials/
    └── encoding/
        ├── index.md                    # Encoding tutorials overview
        ├── 01-your-first-encoding.md   # Complete walkthrough
        ├── 02-handling-machloket.md    # Dispute encoding tutorial
        ├── 03-complex-conditions.md    # Context-sensitive rules
        ├── 04-testing-strategies.md    # Writing effective tests
        └── 05-review-process.md        # Navigating review
```

**Content for `docs/tutorials/encoding/01-your-first-encoding.md`:**
```markdown
# Tutorial: Your First Encoding

In this tutorial, you'll encode a simple seif from Shulchan Aruch Yoreh Deah
using the mistaber-skills plugin. We'll encode YD 89:1 (waiting between meat
and dairy).

## Prerequisites

- Mistaber installed and working
- Claude Code with mistaber-skills plugin
- Sefaria MCP server configured

## Step 1: Start the Session

```bash
claude "I want to encode YD 89:1"
```

Claude will activate the corpus-prep skill and begin fetching sources.

## Step 2: Review the Corpus Report

After corpus preparation, you'll see a report like:

```
═══════════════════════════════════════════════════════════════
                    CORPUS PREPARATION REPORT
                         YD 89:1
═══════════════════════════════════════════════════════════════

PRIMARY SOURCE
──────────────────────────────────────────────────────────────
Reference: Shulchan Arukh, Yoreh De'ah 89:1
Hebrew: אחר שאכל בשר לא יאכל גבינה עד שישהה שש שעות
Translation: After eating meat, one may not eat cheese until
             waiting six hours.

COMMENTARY ANALYSIS
──────────────────────────────────────────────────────────────
...
```

### Checkpoint 1: Verify Sources

At this checkpoint, verify:
- [ ] Primary text is correct
- [ ] All relevant commentaries included
- [ ] Derivation chain is complete
- [ ] Questions are answerable

Type "approved" to continue.

## Step 3: HLL Encoding

[Continues with full walkthrough...]
```

**Effort:** 4-5 hours
**Impact:** High - essential for onboarding encoders

---

### 6.2 Create Machloket Encoding Tutorial

**File to Create:** `/home/dev/prj/hsrs/docs/tutorials/encoding/02-handling-machloket.md`

**Content Outline:**
```markdown
# Tutorial: Encoding a Machloket

Learn to encode disputes between halachic authorities using
the fish and dairy (dag bechalav) example from YD 87:3.

## The Dispute
- Mechaber: Fish + dairy is dangerous (sakana)
- Rema: Fish + dairy is permitted

## Encoding Strategy
1. Base world: Common ground (fish ≠ basar bechalav)
2. Mechaber world: Assert sakana
3. Rema world: Override with no_sakana

## Implementation
[Step-by-step code with explanations]

## Testing the Machloket
[Verification queries for both positions]
```

**Effort:** 3 hours
**Impact:** High - machloket is core functionality

---

### 6.3 Create Advanced Encoding Tutorials

**Files to Create:**
- `docs/tutorials/encoding/03-complex-conditions.md` - Lechatchila/bedieved, hefsed
- `docs/tutorials/encoding/04-testing-strategies.md` - Comprehensive test coverage
- `docs/tutorials/encoding/05-review-process.md` - Navigating human review

**Effort:** 6 hours (2 hours each)
**Impact:** Medium - advanced users

---

## Priority 7: Comprehensive Plugin Documentation

### 7.1 Create Plugin Documentation Site Section

**Problem:** Plugin docs exist only as SKILL.md files - need integrated documentation in main site.

**Files to Create:**
```
docs/
└── plugin/
    ├── index.md                    # Plugin overview
    ├── installation.md             # Setup and configuration
    ├── architecture.md             # How the plugin works
    ├── skills/
    │   ├── index.md                # Skills overview
    │   ├── corpus-prep.md          # Detailed corpus-prep docs
    │   ├── hll-encode.md           # Detailed hll-encode docs
    │   ├── validate.md             # Detailed validate docs
    │   ├── review.md               # Detailed review docs
    │   ├── commit.md               # Detailed commit docs
    │   └── workflow-guide.md       # Detailed workflow-guide docs
    ├── hooks/
    │   ├── index.md                # Hooks overview
    │   ├── session-init.md         # Session initialization hook
    │   ├── phase-gate.md           # Phase enforcement hook
    │   ├── encoding-guard.md       # HLL validation hook
    │   ├── sefaria-logger.md       # Source logging hook
    │   ├── validation-handler.md   # Test result handler
    │   ├── checkpoint-enforcement.md # Approval enforcement
    │   └── git-commit-guard.md     # Commit protection hook
    ├── agents/
    │   └── encoding-orchestrator.md # Orchestrator agent docs
    ├── templates/
    │   ├── index.md                # Template overview
    │   └── customization.md        # How to customize templates
    └── troubleshooting.md          # Plugin-specific issues
```

**Effort:** 8-10 hours
**Impact:** High - makes plugin discoverable and usable

---

### 7.2 Create Detailed Skill Documentation

**Content Structure for each skill (e.g., `docs/plugin/skills/corpus-prep.md`):**

```markdown
# Corpus Preparation Skill

The corpus-prep skill fetches and organizes source texts from Sefaria,
building complete derivation chains for encoding.

## Overview

| Property | Value |
|----------|-------|
| Skill ID | `mistaber:corpus-prep` |
| Trigger | "prepare corpus for YD X:Y", "fetch sources" |
| Checkpoint | Human review of sources |
| Outputs | corpus-report.md, corpus-sources.yaml |

## Phases

### Phase A: Reference Resolution
[Detailed explanation with examples]

### Phase B: Primary Source Extraction
[Detailed explanation with examples]

### Phase C: Commentary Integration
[Detailed explanation with examples]

### Phase D: Derivation Chain Building
[Detailed explanation with examples]

### Phase E: Gap Analysis
[Detailed explanation with examples]

## Configuration Options

| Option | Default | Description |
|--------|---------|-------------|
| commentary_depth | 2 | How many commentary tiers |
| fetch_manuscripts | false | Include manuscript images |

## Output Artifacts

### corpus-report.md
[Format specification and example]

### corpus-sources.yaml
[Schema and example]

## Common Issues

### "Reference not found"
[Troubleshooting steps]

### "Incomplete derivation chain"
[Troubleshooting steps]

## Related Skills
- [HLL Encoding](hll-encode.md) - Next step in pipeline
- [Workflow Guide](workflow-guide.md) - Full pipeline overview
```

**Effort:** 2 hours per skill × 6 skills = 12 hours
**Impact:** High - comprehensive reference

---

### 7.3 Create Hook Documentation

**Content Structure for each hook (e.g., `docs/plugin/hooks/phase-gate.md`):**

```markdown
# Phase Gate Hook

Enforces phase ordering in the encoding workflow, preventing
out-of-sequence file writes.

## Overview

| Property | Value |
|----------|-------|
| Event | PreToolUse |
| Triggers On | Write, Edit to *.lp files |
| Action | BLOCK if phase not approved |

## Behavior

```
User attempts to write .lp file
    │
    ├── Is corpus-prep checkpoint approved?
    │   ├── NO → BLOCK with message
    │   └── YES → Allow write
```

## Configuration

```yaml
# In hooks/phase-gate.yaml
matcher: "Write|Edit"
path_pattern: "*.lp"
requires_checkpoint: "corpus-prep"
```

## Customization

[How to modify the hook]

## Troubleshooting

### "Blocked: corpus-prep checkpoint not approved"
[How to resolve]
```

**Effort:** 1 hour per hook × 7 hooks = 7 hours
**Impact:** Medium - operational clarity

---

### 7.4 Add README to mistaber-skills

**Problem:** No README.md in the plugin root.

**File to Create:** `/home/dev/prj/hsrs/mistaber-skills/README.md`

**Content:**
```markdown
# mistaber-skills

Claude Code plugin for systematic halacha encoding into Mistaber.

## Installation

```bash
claude plugins add mistaber-skills
```

## Skills

| Skill | Purpose |
|-------|---------|
| corpus-prep | Fetch and organize source texts |
| hll-encode | Transform sources to HLL rules |
| validate | Compile and test rules |
| review | Generate review package |
| commit | Finalize and commit |

## Documentation

- [Main Mistaber Docs](https://brainyblaze.github.io/mistraber/)
- [Encoding Workflow Guide](https://brainyblaze.github.io/mistraber/encoding/)

## License

MIT
```

**Effort:** 30 minutes
**Impact:** Medium - discoverability

---

### 5.2 Add Links from Plugin Skills to Main Docs

**Files to Modify:**
- All 6 SKILL.md files in mistaber-skills

**Add to each skill's "Additional Resources" section:**
```markdown
## Main Documentation Links

- [HLL Language Reference](https://brainyblaze.github.io/mistraber/reference/hll-language/)
- [Predicate Registry](https://brainyblaze.github.io/mistraber/reference/predicates/)
- [World Hierarchy](https://brainyblaze.github.io/mistraber/explanation/architecture/kripke-implementation/)
```

**Effort:** 1 hour
**Impact:** Medium - navigation

---

## Implementation Schedule

### Phase 1: Critical Integration (Week 1)
| Task | Effort | Priority |
|------|--------|----------|
| 1.1 Create encoding section (7 files) | 2-3 hrs | P1 |
| 1.2 Update mkdocs.yml nav | 30 min | P1 |
| 1.3 Add cross-references | 30 min | P1 |
| **Phase 1 Total** | **~4 hrs** | |

### Phase 2: Guidelines Documentation (Week 1-2)
| Task | Effort | Priority |
|------|--------|----------|
| 5.1 Encoding guidelines (9 files) | 4-5 hrs | P1 |
| 5.2 Halachic methodology guide | 3-4 hrs | P1 |
| 5.3 Contributing encoding guide | 2 hrs | P2 |
| **Phase 2 Total** | **~10 hrs** | |

### Phase 3: Encoding Tutorials (Week 2)
| Task | Effort | Priority |
|------|--------|----------|
| 6.1 First encoding tutorial | 4-5 hrs | P1 |
| 6.2 Machloket encoding tutorial | 3 hrs | P1 |
| 6.3 Advanced tutorials (3 files) | 6 hrs | P2 |
| **Phase 3 Total** | **~14 hrs** | |

### Phase 4: Plugin Documentation (Week 3-4)
| Task | Effort | Priority |
|------|--------|----------|
| 7.1 Plugin docs structure (15 files) | 8-10 hrs | P1 |
| 7.2 Detailed skill docs (6 files) | 12 hrs | P1 |
| 7.3 Hook documentation (7 files) | 7 hrs | P2 |
| 7.4 Plugin README | 30 min | P2 |
| 7.5 Plugin→Main links | 1 hr | P2 |
| **Phase 4 Total** | **~29 hrs** | |

### Phase 5: Cleanup & Polish (Week 4-5)
| Task | Effort | Priority |
|------|--------|----------|
| 2.1 Consolidate root docs | 1 hr | P2 |
| 2.2 Standardize diagrams | 1 hr | P3 |
| 3.1 Troubleshooting guide | 2-3 hrs | P2 |
| 3.2 Deployment guide | 3-4 hrs | P3 |
| 3.3 Expand FAQ | 2 hrs | P2 |
| 4.1 YAML frontmatter | 1-2 hrs | P4 |
| 4.2 Fix stale links | 15 min | P4 |
| 4.3 Unify terminology | 1 hr | P4 |
| **Phase 5 Total** | **~12 hrs** | |

### Phase 6: 10/10 Polish (Week 5)
| Task | Effort | Priority |
|------|--------|----------|
| 8.1 Unified glossary enhancement | 2 hrs | P1 |
| 8.2 Homepage integration | 30 min | P1 |
| 8.3 Complete cross-linking audit | 2 hrs | P1 |
| 8.5 Breadcrumbs verification | 1 hr | P2 |
| 8.6 Custom 404 page | 15 min | P3 |
| **Phase 6 Total** | **~6 hrs** | |

---

## Total Effort Estimate

| Phase | Effort | Cumulative |
|-------|--------|------------|
| Phase 1 (Integration) | 4 hours | 4 hours |
| Phase 2 (Guidelines) | 10 hours | 14 hours |
| Phase 3 (Tutorials) | 14 hours | 28 hours |
| Phase 4 (Plugin Docs) | 29 hours | 57 hours |
| Phase 5 (Cleanup) | 12 hours | 69 hours |
| Phase 6 (10/10 Polish) | 6 hours | 75 hours |
| **Total** | **~75 hours** | |

**Estimated Timeline:** 4-5 weeks at ~15 hours/week

---

## Priority 8: Final Polish for 10/10

### 8.1 Unified Glossary Enhancement

**Problem:** Current glossary only covers main docs - needs plugin and encoding terms.

**File to Modify:** `/home/dev/prj/hsrs/docs/explanation/glossary.md`

**Add terms:**
- All skill names and their purposes
- All hook names and their functions
- Checkpoint terminology
- Session state concepts
- Artifact types (corpus-report, encoding-report, etc.)

**Effort:** 2 hours
**Impact:** High - unified terminology

---

### 8.2 Homepage Integration

**Problem:** Homepage doesn't mention encoding workflow or plugin.

**File to Modify:** `/home/dev/prj/hsrs/docs/index.md`

**Add:**
```markdown
<div class="grid cards" markdown>

-   :material-pencil:{ .lg .middle } **Encode Halacha**

    ---

    Contribute to the ontology using our AI-assisted encoding workflow.

    [:octicons-arrow-right-24: Start Encoding](encoding/index.md)

</div>
```

**Effort:** 30 minutes
**Impact:** High - discoverability

---

### 8.3 Complete Cross-Linking Audit

**Task:** Ensure every page has appropriate "See Also" or "Related" sections.

**Checklist:**
- [ ] Every tutorial links to relevant reference docs
- [ ] Every reference doc links to relevant tutorials
- [ ] Every guideline links to relevant tutorials and reference
- [ ] Every plugin doc links to main docs equivalents
- [ ] Every skill doc links to its tutorial equivalent

**Effort:** 2 hours
**Impact:** High - navigation excellence

---

### 8.4 Search Optimization

**Task:** Ensure all pages have proper frontmatter for search.

**Standard frontmatter:**
```yaml
---
title: Page Title
description: SEO-friendly description (150-160 chars)
tags:
  - relevant
  - keywords
---
```

**Effort:** 2 hours (already counted in 4.1)
**Impact:** Medium - discoverability

---

### 8.5 Navigation Breadcrumbs Verification

**Task:** Verify MkDocs Material breadcrumbs work correctly for all 54 new pages.

**Effort:** 1 hour
**Impact:** Medium - user orientation

---

### 8.6 404 and Error Pages

**Task:** Create custom 404 page with helpful navigation.

**File to Create:** `/home/dev/prj/hsrs/docs/404.md`

**Content:**
```markdown
# Page Not Found

The page you're looking for doesn't exist. Here's where you might want to go:

- [Home](index.md) - Start here
- [Getting Started](getting-started/index.md) - New to Mistaber?
- [Tutorials](tutorials/index.md) - Learn by doing
- [Encoding](encoding/index.md) - Contribute to the ontology
- [Reference](reference/index.md) - Technical details
```

**Effort:** 15 minutes
**Impact:** Low - user experience polish

---

## Success Metrics

After implementation:

| Metric | Before | Target |
|--------|--------|--------|
| Integration score | 4/10 | **10/10** |
| Overall score | 7.5/10 | **10/10** |
| Encoding discoverability | None | Clear path |
| Encoding tutorials | 0 | 6 complete |
| Plugin docs in main site | 0 | 28 pages |
| Guidelines docs | 0 | 11 pages |
| Duplicate files | 6 | 0 |
| Missing troubleshooting | Yes | Complete guide |

### What 10/10 Integration Requires

| Requirement | How We Achieve It |
|-------------|-------------------|
| Bidirectional linking | Every plugin doc links to main docs AND vice versa |
| Unified navigation | Plugin is a top-level nav section, not separate site |
| Cross-referenced glossary | Single glossary covers all terms (halachic + technical) |
| Consistent terminology | Terminology guide enforced across all 100+ files |
| No duplicates | Symlinks for CONTRIBUTING, CHANGELOG, CODE_OF_CONDUCT |
| Clear user journeys | 3 documented paths: Users, Encoders, Developers |
| Seamless discovery | Encoding mentioned in Getting Started, Tutorials, and homepage |

### What 10/10 Overall Requires

| Requirement | How We Achieve It |
|-------------|-------------------|
| Complete technical reference | API, CLI, HLL, predicates, ASP all documented |
| Progressive tutorials | 5 basic + 6 encoding tutorials (beginner → advanced) |
| Comprehensive guidelines | 11 guideline docs covering all encoding decisions |
| Full plugin documentation | 28 pages: every skill, hook, agent, template |
| Troubleshooting | Dedicated guide + FAQ expansion + plugin troubleshooting |
| Deployment docs | Production deployment guide |
| Contributor onboarding | Contributing encoding guide with clear workflow |
| Edge case coverage | Guidelines address all edge cases and exceptions |
| Example coverage | 3 case studies + complete encoding walkthrough examples |
| Search & discoverability | MkDocs search indexes all content |

---

## Appendix A: Complete File Inventory

### NEW FILES: Encoding Section (7 files)
```
docs/encoding/
├── index.md
├── getting-started.md
├── corpus-preparation.md
├── hll-encoding.md
├── validation-testing.md
├── review-approval.md
└── commit-finalization.md
```

### NEW FILES: Guidelines Section (9 files)
```
docs/guidelines/
├── index.md
├── encoding-methodology.md
├── halachic-accuracy.md
├── halachic-concepts.md
├── source-attribution.md
├── machloket-handling.md
├── world-scoping.md
├── predicate-selection.md
├── testing-requirements.md
├── review-standards.md
└── contributing-encoding.md
```

### NEW FILES: Encoding Tutorials (6 files)
```
docs/tutorials/encoding/
├── index.md
├── 01-your-first-encoding.md
├── 02-handling-machloket.md
├── 03-complex-conditions.md
├── 04-testing-strategies.md
└── 05-review-process.md
```

### NEW FILES: Plugin Documentation (28 files)
```
docs/plugin/
├── index.md
├── installation.md
├── architecture.md
├── troubleshooting.md
├── skills/
│   ├── index.md
│   ├── corpus-prep.md
│   ├── hll-encode.md
│   ├── validate.md
│   ├── review.md
│   ├── commit.md
│   └── workflow-guide.md
├── hooks/
│   ├── index.md
│   ├── session-init.md
│   ├── phase-gate.md
│   ├── encoding-guard.md
│   ├── sefaria-logger.md
│   ├── validation-handler.md
│   ├── checkpoint-enforcement.md
│   └── git-commit-guard.md
├── agents/
│   ├── index.md
│   └── encoding-orchestrator.md
└── templates/
    ├── index.md
    └── customization.md
```

### NEW FILES: Other (5 files)
```
docs/getting-started/troubleshooting.md
docs/development/deployment.md
docs/_includes/world-hierarchy.md
docs/404.md
mistaber-skills/README.md
```

### Files to Modify (16 files)
1. `/home/dev/prj/hsrs/mkdocs.yml` - Add all new navigation sections
2. `/home/dev/prj/hsrs/docs/index.md` - Add encoding card + plugin mention
3. `/home/dev/prj/hsrs/docs/tutorials/index.md` - Add encoding tutorials section
4. `/home/dev/prj/hsrs/docs/tutorials/03-writing-rules.md` - Add cross-link to encoding
5. `/home/dev/prj/hsrs/docs/tutorials/04-encoding-machloket.md` - Add cross-link
6. `/home/dev/prj/hsrs/docs/tutorials/05-extending-ontology.md` - Add cross-link
7. `/home/dev/prj/hsrs/docs/getting-started/index.md` - Add encoding path mention
8. `/home/dev/prj/hsrs/docs/getting-started/faq.md` - Expand with encoding FAQs
9. `/home/dev/prj/hsrs/docs/explanation/glossary.md` - Add 50+ plugin/encoding terms
10. `/home/dev/prj/hsrs/examples/README.md` - Fix stale paths
11. `/home/dev/prj/hsrs/mistaber-skills/skills/corpus-prep/SKILL.md` - Add main docs links
12. `/home/dev/prj/hsrs/mistaber-skills/skills/hll-encode/SKILL.md` - Add main docs links
13. `/home/dev/prj/hsrs/mistaber-skills/skills/validate/SKILL.md` - Add main docs links
14. `/home/dev/prj/hsrs/mistaber-skills/skills/review/SKILL.md` - Add main docs links
15. `/home/dev/prj/hsrs/mistaber-skills/skills/commit/SKILL.md` - Add main docs links
16. `/home/dev/prj/hsrs/mistaber-skills/skills/workflow-guide/SKILL.md` - Add main docs links

### Files to Replace with Symlinks (3 files)
1. `/home/dev/prj/hsrs/docs/development/contributing.md` → `../../CONTRIBUTING.md`
2. `/home/dev/prj/hsrs/docs/development/code-of-conduct.md` → `../../CODE_OF_CONDUCT.md`
3. `/home/dev/prj/hsrs/docs/development/changelog.md` → `../../CHANGELOG.md`

---

## Appendix B: Updated mkdocs.yml Navigation

```yaml
nav:
  - Home: index.md

  - Getting Started:
    - getting-started/index.md
    - What is Mistaber?: getting-started/what-is-mistaber.md
    - Installation: getting-started/installation.md
    - Quick Start: getting-started/quick-start.md
    - Scientific Contributions: getting-started/scientific-contributions.md
    - Troubleshooting: getting-started/troubleshooting.md
    - FAQ: getting-started/faq.md

  - Tutorials:
    - tutorials/index.md
    - Your First Query: tutorials/01-first-query.md
    - Understanding Worlds: tutorials/02-understanding-worlds.md
    - Writing Rules: tutorials/03-writing-rules.md
    - Encoding Machloket: tutorials/04-encoding-machloket.md
    - Extending Ontology: tutorials/05-extending-ontology.md
    - Case Studies:
      - Basar Bechalav: tutorials/case-studies/basar-bechalav.md
      - Fish & Dairy Dispute: tutorials/case-studies/fish-dairy-machloket.md
      - Bitul Shishim: tutorials/case-studies/bitul-shishim.md
    - Encoding Tutorials:                          # NEW
      - tutorials/encoding/index.md
      - Your First Encoding: tutorials/encoding/01-your-first-encoding.md
      - Handling Machloket: tutorials/encoding/02-handling-machloket.md
      - Complex Conditions: tutorials/encoding/03-complex-conditions.md
      - Testing Strategies: tutorials/encoding/04-testing-strategies.md
      - Review Process: tutorials/encoding/05-review-process.md

  - Encoding:                                       # NEW SECTION
    - encoding/index.md
    - Getting Started: encoding/getting-started.md
    - Corpus Preparation: encoding/corpus-preparation.md
    - HLL Encoding: encoding/hll-encoding.md
    - Validation: encoding/validation-testing.md
    - Review & Approval: encoding/review-approval.md
    - Commit: encoding/commit-finalization.md

  - Guidelines:                                     # NEW SECTION
    - guidelines/index.md
    - Encoding Methodology: guidelines/encoding-methodology.md
    - Halachic Accuracy: guidelines/halachic-accuracy.md
    - Halachic Concepts: guidelines/halachic-concepts.md
    - Source Attribution: guidelines/source-attribution.md
    - Machloket Handling: guidelines/machloket-handling.md
    - World Scoping: guidelines/world-scoping.md
    - Predicate Selection: guidelines/predicate-selection.md
    - Testing Requirements: guidelines/testing-requirements.md
    - Review Standards: guidelines/review-standards.md
    - Contributing Encodings: guidelines/contributing-encoding.md

  - Plugin:                                         # NEW SECTION
    - plugin/index.md
    - Installation: plugin/installation.md
    - Architecture: plugin/architecture.md
    - Skills:
      - plugin/skills/index.md
      - Corpus Prep: plugin/skills/corpus-prep.md
      - HLL Encode: plugin/skills/hll-encode.md
      - Validate: plugin/skills/validate.md
      - Review: plugin/skills/review.md
      - Commit: plugin/skills/commit.md
      - Workflow Guide: plugin/skills/workflow-guide.md
    - Hooks:
      - plugin/hooks/index.md
      - Session Init: plugin/hooks/session-init.md
      - Phase Gate: plugin/hooks/phase-gate.md
      - Encoding Guard: plugin/hooks/encoding-guard.md
      - Sefaria Logger: plugin/hooks/sefaria-logger.md
      - Validation Handler: plugin/hooks/validation-handler.md
      - Checkpoint Enforcement: plugin/hooks/checkpoint-enforcement.md
      - Git Commit Guard: plugin/hooks/git-commit-guard.md
    - Agents:
      - plugin/agents/index.md
      - Encoding Orchestrator: plugin/agents/encoding-orchestrator.md
    - Templates:
      - plugin/templates/index.md
      - Customization: plugin/templates/customization.md
    - Troubleshooting: plugin/troubleshooting.md

  - Reference:
    - reference/index.md
    - CLI Reference: reference/cli.md
    - Python API: reference/api.md
    - HLL Language: reference/hll-language.md
    - Predicate Registry: reference/predicates.md
    - ASP Rules: reference/asp-rules.md
    - Extension Protocol: reference/extension-protocol.md

  - Explanation:
    - explanation/index.md
    - Architecture:
      - System Overview: explanation/architecture/system-overview.md
      - Engine Internals: explanation/architecture/engine-internals.md
      - Compiler Pipeline: explanation/architecture/compiler-pipeline.md
      - Kripke Implementation: explanation/architecture/kripke-implementation.md
      - Ontology Structure: explanation/architecture/ontology-structure.md
      - Data Flows: explanation/architecture/data-flows.md
    - Formal Foundations:
      - Modal Logic: explanation/formal/modal-logic.md
      - Deontic Logic: explanation/formal/deontic-logic.md
      - Upper Ontology: explanation/formal/upper-ontology.md
      - Multi-World Semantics: explanation/formal/multi-world-semantics.md
      - Safek Calculus: explanation/formal/safek-calculus.md
      - Source Chain: explanation/formal/source-chain.md
    - Glossary: explanation/glossary.md

  - Development:
    - development/index.md
    - Contributing: development/contributing.md
    - Code of Conduct: development/code-of-conduct.md
    - Deployment: development/deployment.md
    - Changelog: development/changelog.md
```

---

## Appendix C: Content Dependencies

```mermaid
graph TD
    subgraph "User Journey"
        GS[Getting Started] --> TUT[Tutorials]
        TUT --> ENC_TUT[Encoding Tutorials]
        ENC_TUT --> ENC[Encoding Section]
        ENC --> GUIDE[Guidelines]
        GUIDE --> PLUGIN[Plugin Docs]
    end

    subgraph "Reference Path"
        REF[Reference] --> PLUGIN
        GUIDE --> REF
    end

    subgraph "Deep Dive"
        EXP[Explanation] --> GUIDE
        EXP --> PLUGIN
    end
```

### Reading Order Recommendations

**For Users (Query/Use):**
1. Getting Started → Tutorials → Case Studies

**For Encoders (Contribute):**
1. Getting Started → Tutorials → Encoding Tutorials → Guidelines → Plugin

**For Developers (Extend):**
1. Reference → Explanation → Plugin → Guidelines
