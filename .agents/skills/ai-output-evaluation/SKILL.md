---
name: ai-output-evaluation
description: Measures detection rate, false positives/negatives, root-cause accuracy, and token cost using real test fixtures. Don't use for inventing unmeasured scores.
---

# ai-output-evaluation

**Domain:** AI Agent Engineering

## Scope & Responsibility
Measures detection rate, false positives/negatives, root-cause accuracy, and token cost using real test fixtures. Don't use for inventing unmeasured scores.

## Required Inputs
- Test fixtures
- Hook/engine outputs

## Workflow Steps
1. Run automated eval suite on known-bug fixtures.
2. Compute real TP/FP/FN, latency, cache hit rate, and token bounds.
3. Report exact measured figures; never substitute estimates.
4. Track regressions across prompt/hook/skill changes.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Read-only evaluation; never mutate ground-truth labels to inflate scores.

## Related Skills (Invoke Only When Needed)
- `testing-engineering`
- `ai-agent-governance`
