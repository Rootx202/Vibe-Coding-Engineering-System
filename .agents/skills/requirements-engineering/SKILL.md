---
name: requirements-engineering
description: Converts user goals into testable functional, non-functional, and acceptance criteria. Don't use for code implementation or bug debugging.
---

# requirements-engineering

**Domain:** Software Engineering

## Scope & Responsibility
Converts user goals into testable functional, non-functional, and acceptance criteria. Don't use for code implementation or bug debugging.

## Required Inputs
- Clear task statement
- Existing feature context

## Workflow Steps
1. Extract actors, goals, constraints, and edge cases.
2. Write verifiable acceptance criteria (Given/When/Then).
3. Identify security, privacy, and performance NFRs.
4. Flag ambiguous items before editing code.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
No code mutation; outputs structured spec only.

## Related Skills (Invoke Only When Needed)
- `software-architecture`
- `testing-engineering`
