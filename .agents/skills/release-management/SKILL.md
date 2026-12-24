---
name: release-management
description: Coordinates versioning, changelogs, release gates, and rollback readiness. Don't use for routine local linting.
---

# release-management

**Domain:** Software Engineering

## Scope & Responsibility
Coordinates versioning, changelogs, release gates, and rollback readiness. Don't use for routine local linting.

## Required Inputs
- Git history
- Release Gate check report

## Workflow Steps
1. Run Release Gate checks across the repository.
2. Verify SemVer bump and changelog entries match commits.
3. Confirm rollback procedure and backup plan.
4. Block release if critical/high security findings remain.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Human approval required before tagging/publishing/pushing.

## Related Skills (Invoke Only When Needed)
- `devops-deployment`
- `testing-engineering`
