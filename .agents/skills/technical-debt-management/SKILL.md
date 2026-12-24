---
name: technical-debt-management
description: Quantifies, prioritizes, and safely retires legacy code and deprecated patterns. Don't use for active production outages (use incident-response).
---

# technical-debt-management

**Domain:** Software Engineering

## Scope & Responsibility
Quantifies, prioritizes, and safely retires legacy code and deprecated patterns. Don't use for active production outages (use incident-response).

## Required Inputs
- Project maps
- Security/quality findings

## Workflow Steps
1. Identify high-churn, low-coverage, high-risk modules.
2. Rank remediation by risk, impact, and effort.
3. Plan incremental strangler-fig refactors with regression tests.
4. Track remaining debt without silent hacks.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Never remove legacy paths without verifying callers.

## Related Skills (Invoke Only When Needed)
- `testing-engineering`
- `software-architecture`
