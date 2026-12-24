---
name: code-review-audit
description: Performs evidence-based diff audits for bugs, regressions, security, and scope creep. Don't use for writing new features from scratch.
---

# code-review-audit

**Domain:** Security, Quality & Reliability

## Scope & Responsibility
Performs evidence-based diff audits for bugs, regressions, security, and scope creep. Don't use for writing new features from scratch.

## Required Inputs
- git diff
- Relevant project maps

## Workflow Steps
1. Inspect git diff line by line against task requirements.
2. Flag scope creep, missing tests, and silent error swallowing.
3. Classify findings strictly with severity and file:line evidence.
4. Verify claim-to-evidence alignment.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Read-only audit by default.

## Related Skills (Invoke Only When Needed)
- `secure-development`
- `testing-engineering`
