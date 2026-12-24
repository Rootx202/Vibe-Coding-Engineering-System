---
name: project-intelligence-mapping
description: Builds and updates 10 evidence-based engineering maps (structure, architecture, dependency, data flow, API, DB, auth, feature-to-code, tests, security/risk) via real code analysis. Don't use for simple typo edits.
---

# project-intelligence-mapping

**Domain:** Project Intelligence & Mapping

## Scope & Responsibility
Builds and updates 10 evidence-based engineering maps (structure, architecture, dependency, data flow, API, DB, auth, feature-to-code, tests, security/risk) via real code analysis. Don't use for simple typo edits.

## Required Inputs
- Project root directory
- Git status / changed files

## Workflow Steps
1. Run `python3 engine/cli.py map <project_root>` to analyze real source files and ASTs.
2. Verify all 10 maps in `.vibe/maps/project_intelligence_map.json`.
3. Inspect confidence levels and explicitly report unverified gaps.
4. Trace impacted files and root causes from actual imports/routes/queries.
5. Re-run incrementally after structural or API/DB changes.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Read-only analysis writing only to `.vibe/maps/`.

## Related Skills (Invoke Only When Needed)
- `project-discovery`
- `secure-development`
- `debugging-root-cause`
