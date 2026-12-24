---
name: testing-engineering
description: Authors targeted unit, integration, and regression tests covering critical paths. Don't use for manual UI design reviews.
---

# testing-engineering

**Domain:** Security, Quality & Reliability

## Scope & Responsibility
Authors targeted unit, integration, and regression tests covering critical paths. Don't use for manual UI design reviews.

## Required Inputs
- Test Coverage Map
- Changed functions / bug repro

## Workflow Steps
1. Identify untested source files from the Test Coverage Map.
2. Write deterministic tests for happy paths, boundaries, and regressions.
3. Execute tests and record exact pass/fail evidence.
4. Never skip or weaken failing tests to fake green status.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Report Not Tested if runner is unavailable.

## Related Skills (Invoke Only When Needed)
- `debugging-root-cause`
- `code-quality`
