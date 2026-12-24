---
name: privacy-data-protection
description: Protects PII with minimization, retention limits, redaction, and consent checks. Don't use for unrelated performance tuning.
---

# privacy-data-protection

**Domain:** Security, Quality & Reliability

## Scope & Responsibility
Protects PII with minimization, retention limits, redaction, and consent checks. Don't use for unrelated performance tuning.

## Required Inputs
- Database & Data Flow maps

## Workflow Steps
1. Inventory PII fields in schemas, APIs, and logs.
2. Apply least-data collection and safe redaction.
3. Verify deletion/retention rules and encryption at rest/transit.
4. Flag unmasked PII exposure in errors or traces.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Never commit or log real user PII.

## Related Skills (Invoke Only When Needed)
- `secure-development`
- `compliance-governance`
