---
name: documentation-engineering
description: Maintains concise READMEs, ADRs, API docs, and setup guides aligned with real code. Don't use for inventing unverified claims or marketing copy.
---

# documentation-engineering

**Domain:** Software Engineering

## Scope & Responsibility
Maintains concise READMEs, ADRs, API docs, and setup guides aligned with real code. Don't use for inventing unverified claims or marketing copy.

## Required Inputs
- Source files / CLI flags
- Project structure map

## Workflow Steps
1. Verify every command, path, and flag against actual files.
2. Keep docs concise and linked to source-of-truth files.
3. Record last-reviewed date for external references.
4. Avoid duplicating stale instructions.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Edit only relevant doc sections.

## Related Skills (Invoke Only When Needed)
- `project-intelligence-mapping`
