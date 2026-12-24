---
name: dependency-management
description: Audits, upgrades, and locks dependencies with minimal footprint and CVE checks. Don't use for application business logic bugs.
---

# dependency-management

**Domain:** Software Engineering

## Scope & Responsibility
Audits, upgrades, and locks dependencies with minimal footprint and CVE checks. Don't use for application business logic bugs.

## Required Inputs
- package.json / requirements.txt / lockfiles

## Workflow Steps
1. Verify whether a new package is strictly needed.
2. Check lockfile consistency and known CVE patterns.
3. Pin compatible versions and avoid unnecessary transitive bloat.
4. Require human approval before installing packages.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Human approval required for npm/pip install.

## Related Skills (Invoke Only When Needed)
- `secure-development`
- `compliance-governance`
