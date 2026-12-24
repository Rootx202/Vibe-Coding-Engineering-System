---
name: code-quality
description: Eliminates code duplication, dead code, and complexity smells while preserving behavior. Don't use for security audits (use secure-development).
---

# code-quality

**Domain:** Software Engineering

## Scope & Responsibility
Eliminates code duplication, dead code, and complexity smells while preserving behavior. Don't use for security audits (use secure-development).

## Required Inputs
- Changed files list
- Existing repo conventions

## Workflow Steps
1. Inspect git diff and changed files only.
2. Extract duplicated logic into cohesive helpers.
3. Keep functions focused with explicit types and errors.
4. Run targeted lint/syntax checks.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
No unrelated rewrites outside task scope.

## Related Skills (Invoke Only When Needed)
- `code-review-audit`
- `testing-engineering`
