---
name: debugging-root-cause
description: Traces failures from symptom to verified root cause before applying minimal fixes. Don't use for greenfield architecture planning.
---

# debugging-root-cause

**Domain:** Security, Quality & Reliability

## Scope & Responsibility
Traces failures from symptom to verified root cause before applying minimal fixes. Don't use for greenfield architecture planning.

## Required Inputs
- Error log / stack trace
- Dependency & Data Flow maps

## Workflow Steps
1. Reproduce the failure with exact command/input.
2. Trace call graph and data flow via project maps.
3. Form and test one hypothesis at a time.
4. Apply the minimal fix and add a regression test.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
No speculative shotgun edits across unrelated files.

## Related Skills (Invoke Only When Needed)
- `project-intelligence-mapping`
- `testing-engineering`
