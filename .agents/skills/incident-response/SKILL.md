---
name: incident-response
description: Guides triage, containment, rollback, and blameless postmortems for outages/breaches. Don't use for routine code formatting.
---

# incident-response

**Domain:** Security, Quality & Reliability

## Scope & Responsibility
Guides triage, containment, rollback, and blameless postmortems for outages/breaches. Don't use for routine code formatting.

## Required Inputs
- Incident symptoms
- Recent commits / logs

## Workflow Steps
1. Contain blast radius first (rollback/disable/revoke).
2. Preserve logs and evidence before cleanup.
3. Identify root cause and contributing factors.
4. Add preventive regression tests and hook checks.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Human approval required for production rollbacks or key rotations.

## Related Skills (Invoke Only When Needed)
- `debugging-root-cause`
- `secure-development`
