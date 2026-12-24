---
name: devops-deployment
description: Configures CI/CD, containers, IaC, and safe staged deployments. Don't use for business-logic bug fixing.
---

# devops-deployment

**Domain:** Operations & Infrastructure

## Scope & Responsibility
Configures CI/CD, containers, IaC, and safe staged deployments. Don't use for business-logic bug fixing.

## Required Inputs
- Dockerfile / CI workflows / IaC

## Workflow Steps
1. Use minimal, pinned, non-root container images.
2. Ensure secrets come from runtime secret stores, not images.
3. Include health checks, rollback triggers, and smoke tests.
4. Validate CI configs locally before commit.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Human approval required for production deploy commands.

## Related Skills (Invoke Only When Needed)
- `release-management`
- `secure-development`
