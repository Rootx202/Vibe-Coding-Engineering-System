---
name: project-discovery
description: Inventories an unfamiliar repository's stack, entrypoints, configs, and conventions. Don't use for deep AST relationship mapping (use project-intelligence-mapping).
---

# project-discovery

**Domain:** Software Engineering

## Scope & Responsibility
Inventories an unfamiliar repository's stack, entrypoints, configs, and conventions. Don't use for deep AST relationship mapping (use project-intelligence-mapping).

## Required Inputs
- package.json / pyproject.toml / README.md exist
- Manifest versions read verbatim

## Workflow Steps
1. Inspect manifest files (package.json, pyproject.toml, Cargo.toml, go.mod).
2. Identify build, test, and lint commands.
3. Locate entrypoints, env templates, and CI configs.
4. Summarize verified facts vs unknowns.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Read-only discovery; do not modify project files.

## Related Skills (Invoke Only When Needed)
- `project-intelligence-mapping`
