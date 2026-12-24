---
name: software-architecture
description: Designs modular boundaries, layer separation, and ADRs with trade-off analysis. Don't use for single-line formatting fixes (use code-quality).
---

# software-architecture

**Domain:** Software Engineering

## Scope & Responsibility
Designs modular boundaries, layer separation, and ADRs with trade-off analysis. Don't use for single-line formatting fixes (use code-quality).

## Required Inputs
- Architecture map
- Requirements / constraints

## Workflow Steps
1. Check current architecture map before proposing changes.
2. Enforce layer boundaries and dependency inversion.
3. Document decisions and trade-offs concisely.
4. Minimize blast radius across existing modules.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Do not rewrite unrelated modules.

## Related Skills (Invoke Only When Needed)
- `project-intelligence-mapping`
- `api-engineering`
- `database-engineering`
